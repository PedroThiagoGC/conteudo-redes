# Publicar carrosséis pelo vidIQ (quando a pessoa escolheu o vidIQ)

1. Cada imagem entra na biblioteca antes do post: chame o envio sem imagem para receber `uploadUrl` e `transferId`, envie o arquivo com `curl -X PUT --data-binary @arquivo.jpg "<uploadUrl>"` e chame de novo com o `transferId`. O link vale uma vez e por cerca de 10 minutos.
2. **No máximo 5 links abertos ao mesmo tempo.** Trabalhe em rodadas de 5: pedir 5 links, enviar 5 arquivos, confirmar 5. Guarde o `imageId` de cada slide numa lista na ordem do carrossel.
3. Um rascunho por post com a legenda, as imagens na ordem e o horário. Rascunho com data **não** é agendamento.
4. Mostre a programação e peça aprovação. Só depois mande publicar cada rascunho e confira na lista que o status ficou "agendado".
5. Se a pessoa disser que o vidIQ é só para análise, agende pelo Planner do Meta Business Suite.
