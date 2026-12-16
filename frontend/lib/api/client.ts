export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type PracticeText = { id: string; titulo: string; conteudo: string };

async function lerResposta<T>(resposta: Response): Promise<T> {
  const corpo = await resposta.json().catch(() => null);
  if (!resposta.ok) {
    throw new Error(corpo?.erro ?? `Erro HTTP ${resposta.status}`);
  }
  return corpo as T;
}

export async function listarTextos(): Promise<PracticeText[]> {
  return lerResposta(await fetch(`${API_URL}/textos`));
}

export async function enviarTake(audio: Blob, textoId: string | null): Promise<unknown> {
  const form = new FormData();
  form.append("audio", audio, "take");
  if (textoId) form.append("texto_id", textoId);
  return lerResposta(await fetch(`${API_URL}/sessions`, { method: "POST", body: form }));
}
