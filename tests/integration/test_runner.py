import json
import hashlib
import numpy as np
import pandas as pd
import yaml
from effort_estimation.runner import run_dataset
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor

def test_synthetic_runner_writes_artifacts(tmp_path):
    n=60; idx=np.arange(n); size=idx+1; team=np.where(idx%2==0,"A","B")
    effort=8+size*1.3+np.where(team=="B",3,0)+(idx%7-3)*1.2
    csv=tmp_path/"synthetic.csv"
    pd.DataFrame({"project_id":[f"P{i:03}" for i in range(n)],"Size":size,"Team":team,"Effort":effort}).to_csv(csv,index=False)
    config=tmp_path/"synthetic.yaml"
    config.write_text(yaml.safe_dump({"dataset":"synthetic","analysis_track":"retrospective","target":"Effort","unit":"person-hours","file":str(csv),"primary_features":["Size","Team"],"categorical_features":["Team"],"row_id_column":"project_id"}),encoding="utf8")
    run=run_dataset(config,output_dir=tmp_path/"runs",seeds=[123],models=["median"],include_log_target=False,allow_unapproved_features=True,inner_folds=2)
    required=["run_manifest.json","split_indices.csv","predictions.csv","intervals.csv","point_metrics.csv","interval_metrics.csv","artifact_index.json"]
    assert all((run/name).is_file() for name in required)
    manifest=json.loads((run/"run_manifest.json").read_text(encoding="utf8"))
    assert manifest["dataset"]=="synthetic" and manifest["exploratory"]
    assert manifest["analysis_track"]=="retrospective" and manifest["row_id_column"]=="project_id"
    assert manifest["source_sha256"]==hashlib.sha256(csv.read_bytes()).hexdigest()
    assert manifest["config_sha256"]==hashlib.sha256(config.read_bytes()).hexdigest()
    assert manifest["analysis_rows"]==n and manifest["random_seeds"]==[123]
    pred=pd.read_csv(run/"predictions.csv"); metrics=pd.read_csv(run/"point_metrics.csv"); splits=pd.read_csv(run/"split_indices.csv")
    assert not pred.empty and not metrics.empty and pred.row_id.isin([f"P{i:03}" for i in range(n)]).all()
    sets={part:set(splits.loc[splits.partition==part,"row_position"]) for part in ["fit","calibration","test"]}
    assert sets["fit"].isdisjoint(sets["calibration"]) and sets["fit"].isdisjoint(sets["test"]) and sets["calibration"].isdisjoint(sets["test"])
    intervals=pd.read_csv(run/"intervals.csv")
    assert len(intervals)>0 and len(pd.read_csv(run/"interval_metrics.csv"))>0
    assert np.isfinite(intervals[["actual","lower","upper"]].to_numpy()).all()
    assert (intervals.lower>=0).all() and (intervals.lower<=intervals.upper).all()
    assert intervals.row_id.isin(pred.row_id).all()
    cv=pd.read_csv(run/"cv_results.csv")
    assert {"outer_seed","model","target_transform","fold_count","scoring","candidate_count","best_score","selected_parameters","candidate_parameters","mean_test_score"} <= set(cv.columns)
    fit_details=json.loads((run/"fit_details.json").read_text(encoding="utf8"))
    assert fit_details[0]["cv"]["tuning_status"]=="not applicable"
    assert fit_details[0]["cv"]["candidate_count"]==0
    artifact_index=json.loads((run/"artifact_index.json").read_text(encoding="utf8"))
    assert artifact_index["cv_results"]=="cv_results.csv" and artifact_index["warning_records"]=="warning_records.json"
    warning_records=json.loads((run/"warning_records.json").read_text(encoding="utf8"))
    assert all({"category","message","stage"} <= set(item) for item in warning_records)

def test_warning_records_keep_model_stage_attribution(tmp_path, monkeypatch):
    import warnings
    original=DummyRegressor.fit
    def warn_on_fit(self, X, y, *args, **kwargs):
        warnings.warn("synthetic fit warning", UserWarning)
        return original(self, X, y, *args, **kwargs)
    monkeypatch.setattr(DummyRegressor,"fit",warn_on_fit)
    # Reuse the fixture-building setup from the end-to-end test via one invocation.
    n=60; idx=np.arange(n); team=np.where(idx%2==0,"A","B")
    csv=tmp_path/"synthetic.csv"
    pd.DataFrame({"project_id":[f"P{i:03}" for i in range(n)],"Size":idx+1,"Team":team,"Effort":8+(idx+1)*1.3}).to_csv(csv,index=False)
    config=tmp_path/"synthetic.yaml"
    config.write_text(yaml.safe_dump({"dataset":"synthetic","analysis_track":"retrospective","target":"Effort","file":str(csv),"primary_features":["Size","Team"],"categorical_features":["Team"],"row_id_column":"project_id"}),encoding="utf8")
    run=run_dataset(config,output_dir=tmp_path/"runs",seeds=[123],models=["median"],include_log_target=False,allow_unapproved_features=True,inner_folds=2)
    records=json.loads((run/"warning_records.json").read_text(encoding="utf8"))
    fit_warning=next(item for item in records if item["message"]=="synthetic fit warning")
    assert fit_warning["stage"]=="fit" and fit_warning["model"]=="median"
    assert fit_warning["outer_seed"]==123 and fit_warning["target_transform"]=="raw" and fit_warning["category"]=="UserWarning"

def test_quantile_warnings_are_attributed_to_fit_and_predict(tmp_path, monkeypatch):
    import warnings
    original_fit=GradientBoostingRegressor.fit
    original_predict=GradientBoostingRegressor.predict
    def warn_fit(self, X, y, *args, **kwargs):
        warnings.warn("synthetic quantile fit warning", RuntimeWarning)
        return original_fit(self, X, y, *args, **kwargs)
    def warn_predict(self, X, *args, **kwargs):
        warnings.warn("synthetic quantile predict warning", FutureWarning)
        return original_predict(self, X, *args, **kwargs)
    monkeypatch.setattr(GradientBoostingRegressor,"fit",warn_fit)
    monkeypatch.setattr(GradientBoostingRegressor,"predict",warn_predict)
    n=60; idx=np.arange(n); team=np.where(idx%2==0,"A","B")
    csv=tmp_path/"synthetic.csv"
    pd.DataFrame({"project_id":[f"P{i:03}" for i in range(n)],"Size":idx+1,"Team":team,"Effort":8+(idx+1)*1.3}).to_csv(csv,index=False)
    config=tmp_path/"synthetic.yaml"
    config.write_text(yaml.safe_dump({"dataset":"synthetic","analysis_track":"retrospective","target":"Effort","file":str(csv),"primary_features":["Size","Team"],"categorical_features":["Team"],"row_id_column":"project_id"}),encoding="utf8")
    run=run_dataset(config,output_dir=tmp_path/"runs",seeds=[123],models=["median"],include_log_target=False,allow_unapproved_features=True,inner_folds=2)
    records=json.loads((run/"warning_records.json").read_text(encoding="utf8"))
    fit=next(item for item in records if item["message"]=="synthetic quantile fit warning")
    predict=next(item for item in records if item["message"]=="synthetic quantile predict warning")
    assert fit["stage"]=="fit" and fit["model"]=="gradient_boosting_quantile" and fit["category"]=="RuntimeWarning"
    assert predict["stage"]=="predict" and predict["model"]=="gradient_boosting_quantile" and predict["category"]=="FutureWarning"
    assert fit["outer_seed"]==predict["outer_seed"]==123
    assert "quantile" in fit and "quantile" in predict
