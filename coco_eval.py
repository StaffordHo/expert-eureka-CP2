import sys
import os
import json
import pandas as pd
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

def evaluate_coco(gt_path, pred_json):
    if not os.path.exists(pred_json):
        print(f"Error: Prediction file {pred_json} not found! Run the C++ benchmark first.")
        return

    print(f"Loading Ground Truth from {gt_path}...")
    try:
        coco_gt = COCO(gt_path)
    except Exception as e:
        print(f"Failed to load GT: {e}")
        return

    print(f"Loading Predictions from {pred_json}...")
    try:
        coco_dt = coco_gt.loadRes(pred_json)
    except Exception as e:
        print(f"Failed to load Predictions: {e}")
        return

    print("Running COCO Evaluation...")
    coco_eval = COCOeval(coco_gt, coco_dt, 'bbox')
    coco_eval.evaluate()
    coco_eval.accumulate()
    coco_eval.summarize()
    print("Evaluation Complete!")

if __name__ == '__main__':
    evaluate_coco("annotations/instances_val2017.json", "yolox_coco_preds.json")
