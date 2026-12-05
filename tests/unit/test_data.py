import pytest
import pandas as pd
from effort_estimation.data import (
    DatasetError,
    _validate_arff_row_width,
    apply_row_filter,
    load_dataset,
    normalize_missing_values,
)

def test_load_csv(tmp_path):
    p=tmp_path/"toy.csv"; p.write_text("id,size\nP1,2\nP2,3\n",encoding="utf8")
    frame, types=load_dataset(p); assert frame.shape==(2,2) and types=={}

def test_load_arff(tmp_path):
    p=tmp_path/"toy.arff"; p.write_text("@relation toy\n@attribute size numeric\n@attribute team {A,B}\n@attribute effort numeric\n@data\n10,A,20\n15,B,30\n",encoding="utf8")
    frame, types=load_dataset(p); assert len(frame)==2 and frame.loc[0,"team"]=="A" and "effort" in types

def test_arff_row_width_validator_ignores_commas_inside_quotes():
    text = (
        "@relation toy\n"
        "@attribute description string\n"
        "@attribute team {A,B}\n"
        "@data\n"
        '"design, build",A\n'
    )

    _validate_arff_row_width(text)

@pytest.mark.parametrize("data_row", ["10,A,unexpected", "10"])
def test_arff_row_with_wrong_number_of_values_raises_dataset_error(tmp_path, data_row):
    p = tmp_path / "bad-row.arff"
    p.write_text(
        "@relation toy\n"
        "@attribute size numeric\n"
        "@attribute team {A,B}\n"
        "@data\n"
        f"{data_row}\n",
        encoding="utf8",
    )

    with pytest.raises(DatasetError, match="Could not parse"):
        load_dataset(p)

@pytest.mark.parametrize("name,content",[("x.txt","x"),("bad.csv","a,b\n1,2\n3,4,5\n"),("bad.arff","@relation toy\n@attribute effort numeric\n")])
def test_loader_errors(tmp_path,name,content):
    p=tmp_path/name; p.write_text(content,encoding="utf8")
    with pytest.raises(DatasetError): load_dataset(p)

def test_missing_file(tmp_path):
    with pytest.raises(DatasetError): load_dataset(tmp_path/"absent.csv")

def test_normalize_and_filter(toy_frame):
    toy_frame.loc[0, "size"] = -1
    frame,counts=normalize_missing_values(toy_frame,{"size":-1})
    assert frame is not toy_frame and counts=={"size":1} and frame.loc[0,"size"] is not None
    assert pd.isna(frame.loc[0,"size"])
    filtered,info=apply_row_filter(toy_frame,{"method":"complete_cases","columns":["size","effort"]},row_id_column="project_id")
    assert len(filtered)==3 and info["dropped_row_ids"]==["C"]
