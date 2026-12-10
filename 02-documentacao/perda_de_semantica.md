# Observação sobre a perda semântica na exportação da ORIS-ES

Na ORIS-ES, **a principal perda semântica na exportação do Tonto para OWL/gUFO foi o significado temporal das fases da participação em capacitação**. Os eventos de início e de conclusão continuam representados. O que ficou menos explícito foi como **uma mesma participação** muda de fase ao longo do tempo. Ao exportar o perfil com a extensão Tonto, recebemos seis avisos, correspondentes a três pontos. [Diagnóstico da exportação](../05-validacao/evidencias/exportacao-tonto.json)

| Regra do modelo de referência | O que aconteceu na exportação |
| --- | --- |
| **A participação pode mudar de fase e continuar sendo a mesma.** Por exemplo, a participação de Ana pode estar suspensa hoje e ser retomada amanhã. Essa característica se chama *antirrigidez*. | As quatro fases foram exportadas como tipos de evento. A hierarquia foi preservada, mas a antirrigidez deixou de ser expressa formalmente. |
| **Toda participação está em exatamente uma das quatro fases em cada instante.** Ana pode ter sua participação suspensa em maio e concluída em junho. As duas fases seriam incompatíveis no mesmo instante. | O OWL preservou a **completude** das quatro fases. A **exclusividade no mesmo instante** ficou fora da exportação. No projeto, o SHACL verifica se cada participação tem exatamente uma fase no estado dos dados que está sendo validado. |
| **Uma participação concluída exige exatamente um evento de conclusão efetiva.** | Na classe `ParticipacaoConcluida`, o OWL expressou diretamente apenas “pelo menos um”. A regra geral da participação ainda limita a conclusão a **no máximo uma**, e esse limite também vale para a conclusão efetiva. Portanto, a unicidade continua garantida. O que se perdeu foi a formulação do limite **especificamente naquela fase**. |

Essas diferenças podem ser conferidas no modelo homologado, no OWL exportado e na regra SHACL de fase única. [Modelo homologado entregue](../01-ontologia/oris_es.tonto), [OWL exportado, linha 226](../01-ontologia/gufo/oris_es.ttl) e [regra SHACL de fase única, linha 214](../01-ontologia/gufo/restricoes.ttl).
