# 006 — Métricas corporais

## Contexto

Cálculo, no navegador, das métricas por segundo a partir dos landmarks do MediaPipe, mais um indicador ao vivo durante a gravação. A lógica é de funções puras que recebem landmarks e devolvem números; o MediaPipe fica num adaptador. O resultado é o JSON `SecondSample[]` do contrato da spec 004. O vídeo nunca sai do navegador.

## Requisitos

- **RF-01** Tipos de entrada `FrameLandmarks` (tempo, rosto, pose, mãos e blendshapes) independentes do MediaPipe, em `lib/video-analysis/`.
- **RF-02** `MetricasConfig`: limites e fatores (ângulo máximo de olhar, inclinação de cabeça baixa, limite de sorriso, tolerância de postura, quadros por segundo), nomeados e ajustáveis, sem números mágicos.
- **RF-03** Funções puras, uma por métrica, cada uma devolvendo 0 ou 1 por quadro:
  - `contatoVisual`: cabeça de frente para a câmera e íris centradas nos olhos;
  - `cabecaBaixa`: inclinação (pitch) da cabeça abaixo do limite;
  - `maosVisiveis`: ao menos uma mão detectada no quadro;
  - `postura`: ombros nivelados e cabeça alinhada com eles.
- **RF-04** `gestos`: intensidade de 0 a 1 do deslocamento dos punhos no segundo, normalizado pela largura dos ombros.
- **RF-05** `sorriso`: média dos blendshapes de sorriso acima do limite.
- **RF-06** `agregarPorSegundo(frames, config) -> SecondSample[]`: proporção de quadros do segundo que satisfazem cada métrica. Segundo sem quadros ou sem rosto detectado é registrado com proporções 0 e um marcador `semRosto`, não descartado.
- **RF-07** Interface `LandmarkSource` e adaptador `MediaPipeLandmarkSource` com `@mediapipe/tasks-vision` (FaceLandmarker com blendshapes, PoseLandmarker e HandLandmarker), amostrando em 10 quadros/s.
- **RF-08** Arquivos WASM e modelos `.task` servidos de `public/mediapipe/`, nunca de CDN, para funcionar sem rede e sem enviar nada a terceiros.
- **RF-09** Hook `useMetricasAoVivo`: roda a análise enquanto grava e expõe contato visual dos últimos 5 s, cabeça baixa e mãos visíveis para o indicador.
- **RF-10** Indicador ao vivo apenas de apresentação: alerta discreto quando contato visual (5 s) cai abaixo do limite ou a cabeça fica baixa.
- **RF-11** Ao parar a gravação, o hook entrega `SecondSample[]` para o envio da 005 (campo `corpo`).
- **RF-12** Se o MediaPipe falhar ao carregar, o treino segue só com áudio e um aviso, enviando `corpo` vazio.

## Critérios de aceite

- **CA-01** Dado rosto de frente com íris centradas, então `contatoVisual == 1`; com cabeça virada além do limite, `0`.
- **CA-02** Dada inclinação de cabeça abaixo do limite, então `cabecaBaixa == 1`.
- **CA-03** Dado quadro sem mãos, então `maosVisiveis == 0`; com uma mão, `1`.
- **CA-04** Dados ombros nivelados e cabeça alinhada, então `postura == 1`; ombro inclinado além da tolerância, `0`.
- **CA-05** Dados punhos parados, então `gestos == 0`; punhos se movendo mais que uma largura de ombro por segundo, `gestos == 1`.
- **CA-06** Dado blendshape de sorriso acima do limite em 3 de 10 quadros, então `sorriso == 0,3` no segundo.
- **CA-07** Dados 10 quadros em 1 s com 8 de contato visual, então `contato_visual == 0,8` nesse segundo.
- **CA-08** Dado segundo sem rosto, então proporções 0 e `semRosto == true`.
- **CA-09** Dados quadros de 0 a 2,9 s, então `agregarPorSegundo` devolve amostras para os segundos 0, 1 e 2, ordenadas.
- **CA-10** Dada saída de `agregarPorSegundo`, então todos os campos estão entre 0 e 1 e seguem os nomes do contrato da 004 (`segundo`, `contato_visual`, `cabeca_baixa`, `maos_visiveis`, `gestos`, `postura`, `sorriso`).
- **CA-11** Dado `LandmarkSource` falso, quando `useMetricasAoVivo` consome 5 s de quadros, então o indicador reflete a proporção da janela.
- **CA-12** Dada falha no carregamento do modelo, então o treino continua e o envio leva `corpo` vazio.
- **CA-13** Nenhuma requisição de rede é feita por causa de vídeo, landmarks ou modelos (teste com `fetch` falso e verificação dos caminhos de assets).

## Decisões propostas

- Landmarks de exemplo (JSON) ficam em `tests/fixtures/` e alimentam os testes das funções puras; sem câmera real.
- `semRosto` é um campo extra do frontend; o backend ignora campos desconhecidos até a 004 decidir usá-lo (a alinhar).
- Limites iniciais são chutes a calibrar no primeiro take real; qualquer mudança passa pela spec (regra 6 do CLAUDE.md).

## Questões em aberto

1. Aceita `semRosto` no contrato da 004? Alternativa: omitir o segundo.
2. Os quatro métodos de `gestos`, `postura`, `contato visual` e `cabeça baixa` usam heurísticas simples sobre landmarks; aceita a V1 sem estimar o olhar por modelo dedicado?
3. Peso do modelo: FaceLandmarker + PoseLandmarker + HandLandmarker rodando a 10 fps pode pesar em notebooks fracos. Aceita 5 fps como fallback automático?

## Fora de escopo

Cruzamento com a fala (007, no backend), gravação de vídeo, detecção de emoção além do sorriso, múltiplas pessoas no quadro.
