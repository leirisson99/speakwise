# 005 — Gravação no navegador

## Contexto

Tela de treino em `/`: o usuário escolhe um texto (ou fala livre), lê no teleprompter, grava e envia **só o áudio** ao backend. O vídeo aparece na tela como espelho e alimenta a análise corporal (spec 006), mas nunca é gravado nem enviado. Mostra o resultado devolvido pela API.

## Requisitos

- **RF-01** Seleção de texto: lista vinda de `GET /textos` e a opção "Fala livre" (sem `texto_id`).
- **RF-02** Pré-visualização da câmera espelhada, com pedido de permissão de câmera e microfone e mensagens claras quando negada ou ausente.
- **RF-03** Interface `AudioRecorder` em `lib/recording/` e adaptador sobre `MediaRecorder` que grava **apenas a trilha de áudio** do stream, em `audio/webm;codecs=opus`. Nenhum `MediaRecorder` recebe a trilha de vídeo.
- **RF-04** Máquina de estados do treino: `ocioso → preparando → pronto → gravando → enviando → concluido | erro`, em um hook `useTreino` com a lógica; o componente só exibe.
- **RF-05** Teleprompter: função pura `palavraAtual(palavras, tempoDecorrido, velocidadePpm)` define a palavra destacada; velocidade ajustável (padrão 140 ppm). Rolagem acompanha a palavra atual.
- **RF-06** Limite de duração igual ao do backend (padrão 5 min): ao atingir, para a gravação e envia.
- **RF-07** Envio via cliente da 010: `POST /sessions` multipart com `audio`, `texto_id` (se houver) e `corpo` (JSON de `SecondSample[]`, vazio enquanto a 006 não existir).
- **RF-08** Tela de resultado (`ResultadoDoTake`, reutilizável na 011): ritmo, vícios, pausas longas, palavras pouco claras, clareza e trocas (se houver referência), métricas corporais, momentos e feedback quando presentes; campos ausentes não quebram a tela.
- **RF-09** Estado de envio com indicador de progresso e opção "Tentar de novo" sem regravar, quando a falha for de rede ou do servidor.
- **RF-10** Tratamento de erros da API: `NoSpeechDetected` (422) vira "Não ouvimos fala; tente de novo"; `InvalidAudio` (415) e demais mostram a mensagem retornada.

## Critérios de aceite

- **CA-01** Dado `palavraAtual` com 140 ppm, quando passam 60 s num texto de 140 palavras, então o índice é o da última palavra.
- **CA-02** Dado `palavraAtual` com tempo 0, então o índice é 0; com tempo maior que o texto, fica na última palavra.
- **CA-03** Dado `FakeAudioRecorder`, quando `useTreino` inicia e para a gravação, então passa por `pronto → gravando → enviando → concluido`.
- **CA-04** Dada permissão negada, então o estado é `erro` com mensagem de permissão e a opção de tentar de novo.
- **CA-05** Dado stream com trilhas de áudio e vídeo, quando o adaptador grava, então o `MediaRecorder` recebe um stream só com áudio (teste com `MediaStream` falso).
- **CA-06** Dado `fetch` falso, quando o envio ocorre, então o corpo multipart tem `audio`, `texto_id` e `corpo`, e **nenhuma parte de vídeo**.
- **CA-07** Dado resposta 422 de fala não detectada, então a tela mostra a mensagem de fala não detectada e permite regravar.
- **CA-08** Dada falha de rede no envio, então "Tentar de novo" reenvia o mesmo áudio sem nova gravação.
- **CA-09** Dado limite de 5 min atingido, então a gravação para e o envio começa sozinho.
- **CA-10** Dada sessão sem clareza, momentos ou feedback, então `ResultadoDoTake` renderiza sem erro e sem seções vazias.
- **CA-11** Dado `GET /textos` com falha, então a tela segue funcionando em "Fala livre" e avisa do erro.

## Decisões propostas

- O vídeo é exibido num `<video>` local (`srcObject`) e jamais passa por `MediaRecorder`: é a garantia técnica da regra de privacidade.
- Sem biblioteca de estado global; `useReducer` dentro de `useTreino`.
- Teste de componente usa `FakeAudioRecorder` e `fetch` falso, nunca câmera real.

## Questões em aberto

1. Velocidade padrão do teleprompter: 140 ppm serve, ou prefere seguir a faixa de ritmo da spec 001?
2. Quer contagem regressiva (3 s) antes de começar a gravar?
3. Após o resultado, o botão principal é "Gravar de novo" com o mesmo texto?

## Fora de escopo

Métricas corporais (006), gráficos (011), upload de arquivo de áudio pronto, edição ou reprodução do take.
