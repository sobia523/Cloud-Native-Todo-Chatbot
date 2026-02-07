# Todo Full-Stack Application Helm Chart

This Helm chart deploys a complete Todo Full-Stack Web Application consisting of a Next.js frontend and a FastAPI backend.

## Prerequisites

- Kubernetes cluster (tested with Minikube)
- Helm 3.x
- Docker images built and available (todo-frontend:latest and todo-backend:latest)

## Quick Start

### Using the manifest file directly:

```bash
kubectl apply -f k8s-manifest.yaml
```

### Using Helm:

1. Build your Docker images:
   ```bash
   # From the project root
   cd frontend && docker build -t todo-frontend:latest .
   cd ../backend && docker build -t todo-backend:latest .
   ```

2. Install the chart:
   ```bash
   helm install todo-app todo-chatbot/
   ```

3. Check the status:
   ```bash
   kubectl get pods
   kubectl get services
   ```

## Values Configuration

The following table lists the configurable parameters of the todo-app chart and their default values.

### Frontend Parameters

| Parameter                         | Description                                   | Default                             |
|-----------------------------------|-----------------------------------------------|-------------------------------------|
| `frontend.replicaCount`           | Number of frontend pods                       | `1`                                 |
| `frontend.image.repository`       | Frontend image repository                     | `todo-frontend`                     |
| `frontend.image.pullPolicy`       | Frontend image pull policy                    | `IfNotPresent`                      |
| `frontend.image.tag`              | Frontend image tag                            | `latest`                            |
| `frontend.service.port`           | Frontend service port                         | `3000`                              |

### Backend Parameters

| Parameter                         | Description                                   | Default                             |
|-----------------------------------|-----------------------------------------------|-------------------------------------|
| `backend.replicaCount`            | Number of backend pods                        | `1`                                 |
| `backend.image.repository`        | Backend image repository                      | `todo-backend`                      |
| `backend.image.pullPolicy`        | Backend image pull policy                     | `IfNotPresent`                      |
| `backend.image.tag`               | Backend image tag                             | `latest`                            |
| `backend.service.port`            | Backend service port                          | `8000`                              |

## Architecture

The application consists of:

- **Frontend**: Next.js 14+ application serving the user interface
- **Backend**: FastAPI application providing REST API endpoints
- **Database**: SQLite database (can be changed to PostgreSQL in production)

## Services

- Frontend is exposed on port 3000
- Backend is exposed on port 8000
- Both services are accessible within the cluster

## Ingress

The ingress configuration exposes both frontend and backend services with different hostnames.

## Persistence

The backend uses a PersistentVolumeClaim to store the SQLite database file.

## Troubleshooting

To troubleshoot issues:

1. Check pod status:
   ```bash
   kubectl get pods
   ```

2. Check logs:
   ```bash
   kubectl logs -l app=todo-frontend
   kubectl logs -l app=todo-backend
   ```

3. Check services:
   ```bash
   kubectl get svc
   ```

4. Describe resources for more details:
   ```bash
   kubectl describe pod <pod-name>
   ```