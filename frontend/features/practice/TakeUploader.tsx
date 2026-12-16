"use client";

import { useEffect, useRef, useState } from "react";
import { enviarTake, listarTextos, type PracticeText } from "@/lib/api/client";

export function TakeUploader() {
  const [textos, setTextos] = useState<PracticeText[]>([]);
  const [textoId, setTextoId] = useState("");
  const [audio, setAudio] = useState<Blob | null>(null);
  const [gravando, setGravando] = useState(false);
  const [resultado, setResultado] = useState<string>("");
  const [enviando, setEnviando] = useState(false);
  const gravador = useRef<MediaRecorder | null>(null);

  useEffect(() => {
    listarTextos().then(setTextos).catch((e: Error) => setResultado(`Erro: ${e.message}`));
  }, []);

  async function iniciar() {
    const fluxo = await navigator.mediaDevices.getUserMedia({ audio: true });
    const pedacos: Blob[] = [];
    const rec = new MediaRecorder(fluxo);
    rec.ondataavailable = (e) => pedacos.push(e.data);
    rec.onstop = () => {
      fluxo.getTracks().forEach((t) => t.stop());
      setAudio(new Blob(pedacos, { type: rec.mimeType }));
    };
    rec.start();
    gravador.current = rec;
    setGravando(true);
  }

  function parar() {
    gravador.current?.stop();
    setGravando(false);
  }

  async function enviar() {
    if (!audio) return;
    setEnviando(true);
    try {
      setResultado(JSON.stringify(await enviarTake(audio, textoId || null), null, 2));
    } catch (e) {
      setResultado(`Erro: ${(e as Error).message}`);
    } finally {
      setEnviando(false);
    }
  }

  const texto = textos.find((t) => t.id === textoId);

  return (
    <main className="mx-auto flex w-full max-w-2xl flex-col gap-4 p-8">
      <h1 className="text-2xl font-semibold">Speakwise — teste de envio de áudio</h1>

      <select className="rounded border p-2 text-black" value={textoId} onChange={(e) => setTextoId(e.target.value)}>
        <option value="">Sem texto de referência</option>
        {textos.map((t) => (
          <option key={t.id} value={t.id}>{t.titulo}</option>
        ))}
      </select>
      {texto && <p className="rounded bg-zinc-100 p-3 text-black">{texto.conteudo}</p>}

      <div className="flex flex-wrap items-center gap-3">
        <button className="rounded bg-red-600 px-4 py-2 text-white" onClick={gravando ? parar : iniciar}>
          {gravando ? "Parar" : "Gravar"}
        </button>
        <label className="text-sm">
          ou arquivo:{" "}
          <input type="file" accept="audio/*" onChange={(e) => setAudio(e.target.files?.[0] ?? null)} />
        </label>
      </div>

      {audio && <audio controls src={URL.createObjectURL(audio)} />}

      <button
        className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
        disabled={!audio || enviando || gravando}
        onClick={enviar}
      >
        {enviando ? "Analisando…" : "Enviar para o backend"}
      </button>

      {resultado && <pre className="overflow-auto rounded bg-zinc-900 p-4 text-sm text-green-300">{resultado}</pre>}
    </main>
  );
}
