import json
import hashlib
import numpy as np
import pandas as pd
import yaml
from effort_estimation.runner import run_dataset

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
