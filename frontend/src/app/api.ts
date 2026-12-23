import axios from 'axios';

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000',
});

/** Prefer the reason sent by the backend; otherwise the server could not be reached. */
export function errorMessage(error: unknown): string {
  if (axios.isAxiosError(error) && error.response) {
    const detail = error.response.data?.detail;
    return typeof detail === 'string' ? detail : 'تعذّر تحليل المحتوى. تأكد منه وحاول مرة أخرى.';
  }
  return 'تعذّر الاتصال بالخادم. تأكد أن الباك إند يعمل ثم حاول مرة أخرى.';
}
