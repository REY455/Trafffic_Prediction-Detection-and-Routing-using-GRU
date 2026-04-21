# Traffic Detection and Prediction System

This project implements a complete traffic management system, including **traffic detection**, **traffic prediction**, and **optimal routing**. It leverages **YOLO for traffic detection**, **GRU/LSTM for traffic prediction**, and **DFS/Dijkstra’s algorithms for best routing**. The system is designed for applications such as daily commuting, emergency vehicle routing, and travel planning.

## Table of Contents
1. Traffic Detection
2. Dataset Creation
3. Traffic Prediction
4. Routing System
5. Application Overview

## Traffic Detection
Traffic detection is implemented using **YOLOv9**.  

**Steps:**
1. Open `yolo9_traffic_detection.ipynb` in **Google Colab**.
2. Upload your **traffic video or image** to Google Drive and link it in the notebook.
3. Run the code to detect vehicles and generate a **CSV output**.  

**Notes:**
- Processing videos can take several hours. It is recommended to process in **splits**.
- The **output format** can be customized in the `detect.py` file after initializing the project.

## Dataset Creation
Custom datasets can be created to train traffic prediction models.  

**Folder:** `customized_dataset`

**Steps:**
1. Use `csv_create` to generate CSV files with **junction and timestamp information**.
2. Use `csv_merge` to combine multiple CSVs into a single file with the following format:  
`timestamp, junction, vehicles, ID`

This dataset will be used to train GRU/LSTM models for traffic prediction.

## Traffic Prediction
Traffic prediction is implemented using **GRU and LSTM models**.  

**Notebook:** `traffic-prediction-gru-and-lstm-new.ipynb`  

**Steps:**
1. Train models for each junction (e.g., `j1.keras`, `j2.keras`, etc.) depending on the number of junctions.
2. Training time may vary based on GPU performance.
3. Save the trained models in: `main_code/junction_models`

These models can be used to integrate traffic prediction into your backend system.

## Routing System
Optimal routing is implemented for traffic-aware navigation.  

**Algorithms Used:**
- **DFS (Depth-First Search)**: For exploring alternative paths.
- **Dijkstra’s Algorithm**: For calculating the shortest path based on predicted traffic.

This enables dynamic route planning for:
- Daily commuters  
- Emergency vehicles  
- Travel planning

## Application Overview
The complete system integrates **traffic detection**, **prediction**, and **routing** to assist with:
- **Traffic management**  
- **Smart routing decisions**  
- **Emergency response optimization**  

By leveraging **YOLO**, **GRU/LSTM**, and **graph algorithms**, the system provides real-time, data-driven routing recommendations.

## Suggested Improvements
- Integrate a **real-time dashboard** for monitoring traffic.
- Extend support for **multiple cities** with more junctions.
- Optimize **model training** for faster results with GPU acceleration.
