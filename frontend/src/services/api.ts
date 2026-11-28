const API_BASE_URL = "http://127.0.0.1:8000";

export interface HealthResponse {
  status: string;
  application: string;
  mode: string;
}

export async function checkBackendHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/health`);

  if (!response.ok) {
    throw new Error("Backend health check failed");
  }

  return response.json();
}
