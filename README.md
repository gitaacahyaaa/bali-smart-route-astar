# Bali Smart Route Finder

**Bali Smart Route Finder** is a web-based application designed to find and compare travel routes across Bali, Indonesia, using three graph search algorithms: Breadth-First Search (BFS), Dijkstra's Algorithm, and A* (A-Star).

Built with Python and Streamlit, this project demonstrates how Artificial Intelligence search algorithms can be applied to route-finding problems through interactive maps and algorithm performance comparisons.

## Live Demo

**[Launch Bali Smart Route Finder](https://bali-smart-route-astar.streamlit.app/)**

Access the application directly through your browser without installing any software.

## Features

- **Route Finding:** Find routes between selected locations in Bali.
- **Algorithm Comparison:** Compare BFS, Dijkstra, and A* search algorithms.
- **Shortest Distance:** Find routes based on the shortest calculated distance.
- **Travel Time Estimation:** Estimate travel duration based on average travel speeds.
- **Interactive Map:** Visualize routes and locations on an interactive map.
- **Performance Analysis:** Compare distance, estimated travel time, explored nodes, and route segments.
- **Data Validation:** View information about route data accuracy and limitations.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application framework |
| Plotly | Interactive maps and data visualization |
| Pandas | Data processing and manipulation |
| OpenStreetMap | Map and road network data source |

## Search Algorithms

### 1. Breadth-First Search (BFS)

BFS explores nodes level by level, starting from the initial node. It finds a path with the fewest edges but does not consider actual distance or travel time.

### 2. Dijkstra's Algorithm

Dijkstra finds the path with the lowest total cost based on distance or estimated travel time. It guarantees an optimal path when edge weights are non-negative.

### 3. A* Search Algorithm

A* combines the cost of the path already traveled with a heuristic estimate of the remaining distance to the destination. This helps guide the search toward the target more efficiently.

## Application Preview

### Route Map
![Route Map](docs/tampilan-peta.png)

### Algorithm Comparison
![Algorithm Comparison](docs/tampilan-perbandingan.png)

### Data Accuracy
![Data Accuracy](docs/tampilan-akurasi.png)

## Getting Started

Follow these steps to run the application locally.

**Prerequisites**
- Python 3.9 or later
- Git

**1. Clone the repository**

```bash
git clone https://github.com/gitaacahyaaa/bali-smart-route-astar.git
```

**2. Navigate to the project directory**

```bash
cd bali-smart-route-astar
```

**3. Create a virtual environment**

```bash
python -m venv .venv
```

**4. Activate the virtual environment**

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows:

```bash
.venv\Scripts\activate
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

**6. Run the application**

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

## Project Structure

```text
bali-smart-route-astar/
│
├── app.py
├── main.py
├── requirements.txt
├── README.md
├── LICENSE
│
├── data/
│   ├── bali.json
│   └── referensi_jarak.json
│
├── docs/
│   ├── tampilan-peta.png
│   ├── tampilan-perbandingan.png
│   └── tampilan-akurasi.png
│
├── rute_cerdas/
│   ├── algoritma.py
│   ├── graf.py
│   ├── osm.py
│   ├── validasi.py
│   └── cli.py
│
├── scripts/
│   └── ambil_data_osm.py
│
└── tests/
```

## Data Accuracy and Limitations

The application uses a curated network of locations and road segments as its default data source.

Distance estimates in curated mode have an approximate tolerance of ±10%. Travel times are estimates based on assumed average speeds and do not represent real-time traffic conditions.

A more complete OpenStreetMap road network can be used after downloading the required data through the provided script.

This project is intended for educational purposes and algorithm demonstrations. It is not a replacement for professional navigation applications.

## Testing

Run the following command to execute the available tests:

```bash
python -m unittest discover -s tests -v
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

OpenStreetMap data is subject to the Open Database License (ODbL).

---

**Developed by:** Gita Cahya

**Project:** Bali Smart Route Finder

**Live Demo:** https://bali-smart-route-astar.streamlit.app/
