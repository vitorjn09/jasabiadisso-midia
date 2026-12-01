# Porteiro do Claude

**Problema:** a rotina do Claude acordava 3 vezes por dia (com o Opus) só para olhar se havia pedido no cronograma. Quase sempre não havia, e mesmo assim cada olhada gastava o limite do plano. Quando o limite acabava, as tentativas ficavam na fila e rodavam todas juntas assim que ele voltava.

**Solução:** o workflow `porteiro.yml` olha o cronograma de graça no GitHub e só chama o Claude quando há trabalho.

- **Pedido novo no painel:** o painel salva o `cronograma.json`, o porteiro espera 2 minutos para juntar pedidos feitos em sequência e chama o Claude uma vez.
- **Rede de segurança:** às 10h e às 18h, se algum pedido estiver parado há mais de 2 horas, chama de novo.
- **Sem pedido:** não chama nada. Custo zero.

O fluxo continua o mesmo: você pede no painel e o Claude cria e deixa pronto.

## Configuração (uma vez só)

1. Em **claude.ai/code → Rotinas**, crie uma rotina nova:
   - Repositório: `vitorjn09/jasabiadisso-midia`
   - Modelo: **Sonnet** (o Opus é exagero para isto e custa bem mais)
   - Instruções: copie o texto de `publicador/rotina-claude.md`
   - Agenda: **nenhuma**
   - Gatilho: **API**. Gere o token e copie a URL e o token.
2. No GitHub, em **Settings → Secrets and variables → Actions → New repository secret**, crie:
   - `CLAUDE_ROTINA_URL`: a URL do gatilho
   - `CLAUDE_ROTINA_TOKEN`: o token
3. **Desligue a checagem antiga** de 3 vezes por dia no projeto do Claude. É ela que gasta.
4. Teste em **Actions → Porteiro do Claude → Run workflow**. Com algum pedido no cronograma, ele chama o Claude. Sem pedido, só avisa que não há nada a fazer.

## Ajustes

- `JANELA_MIN` (padrão 30): até quantos minutos um pedido conta como novo.
- `PARADO_H` (padrão 2): depois de quantas horas a rede de segurança chama de novo.
- Os horários da rede de segurança ficam no `cron` do `porteiro.yml` (em UTC).
