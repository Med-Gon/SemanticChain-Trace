# Model weights

The capture endpoint loads `models/best.pt`, the YOLOv8s detector fine-tuned on the
strawberry disease dataset (seed 0). Download `best.pt` from the release assets of this
repository and place it here. Without it the vision module falls back to the COCO
`yolov8n.pt` weights and a colour heuristic, and marks the method as
`chrominance_heuristic` in the credential.
