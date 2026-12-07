package com.orcamento.orcamento_ai.ai;
import com.orcamento.orcamento_ai.model.TipoTransacao;
import com.orcamento.orcamento_ai.model.Transacao;
import com.orcamento.orcamento_ai.model.CategoriaTransacao;
import java.time.LocalDate;
import java.util.List;
import com.orcamento.orcamento_ai.service.TransacaoService;
import com.orcamento.orcamento_ai.exception.RegraNegocioException;
import org.springframework.ai.tool.annotation.Tool;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;

@Component
public class OrcamentoTools {

    private final TransacaoService transacaoService;

    public OrcamentoTools(TransacaoService transacaoService) {
        this.transacaoService = transacaoService;
    }
    private LocalDate resolverData(String data) {

        if (data == null || data.isBlank() || data.equalsIgnoreCase("hoje")) {
            return LocalDate.now();
        }

        if (data.equalsIgnoreCase("ontem")) {
            return LocalDate.now().minusDays(1);
        }

        try {
            return LocalDate.parse(data);
        } catch (RuntimeException ex) {
            throw new RegraNegocioException("Use HOJE, ONTEM ou uma data no formato AAAA-MM-DD.");
        }
    }

    @Tool(description = "Registra uma transação financeira. Para data, use HOJE, ONTEM ou AAAA-MM-DD. Nunca registre sem confirmação quando a intenção do usuário for ambígua.")
    public String registrarTransacao(
            String descricao,
            BigDecimal valor,
            TipoTransacao tipo,
            CategoriaTransacao categoria,
            String referenciaData,
            String chaveIdempotencia
    ) {
        Transacao transacao = new Transacao();

        transacao.setDescricao(descricao);
        transacao.setValor(valor);
        transacao.setTipo(tipo);
        transacao.setCategoria(categoria);
        transacao.setChaveIdempotencia(chaveIdempotencia);

        transacao.setData(resolverData(referenciaData));

        transacaoService.salvar(transacao);

        return "Transação registrada com sucesso";
    }

    @Tool(description = "Consulta o saldo atual, calculando receitas menos despesas.")
    public BigDecimal consultarSaldo() {
        return transacaoService.calcularSaldo();
    }

    @Tool(description = "Lista as transações financeiras registradas para conferência.")
    public List<Transacao> listarTransacoes() {
        return transacaoService.listarTodas();
    }
}
