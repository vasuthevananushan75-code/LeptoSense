# LeptoSense
## Leptospirosis Early Warning System – Sri Lanka

LeptoSense is a research prototype that uses machine learning and environmental data to estimate leptospirosis risk across Sri Lanka.

### Features
- District-level risk prediction
- Machine Learning using Gradient Boosting
- Rainfall, temperature and humidity analysis
- FastAPI backend
- Streamlit dashboard
- PostgreSQL database integration
- Docker deployment

### Technology Stack
- Python 3.12
- FastAPI
- Streamlit
- PostgreSQL 16
- SQLAlchemy
- Scikit-learn
- Pandas
- Docker

### Project Structure
- dashboard/ – Streamlit dashboard
- data/ – Project datasets
- docs/ – Documentation
- models/ – Trained ML models
- scripts/ – Training and validation
- src/ – Application source code
- tests/ – Test files

### Run the Project

Start all services:

    docker compose up -d --build

Check services:

    docker compose ps

### Application URLs

- Dashboard: http://localhost:8501
- API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Health: http://localhost:8000/health

### Database

PostgreSQL stores prediction history in the prediction_history table.

### Disclaimer
This is a research prototype only. Predictions are not official public-health alerts or medical advice.
