package com.orcamento.orcamento_ai;

import com.orcamento.orcamento_ai.exception.RegraNegocioException;
import com.orcamento.orcamento_ai.model.CategoriaTransacao;
import com.orcamento.orcamento_ai.model.TipoTransacao;
import com.orcamento.orcamento_ai.model.Transacao;
import com.orcamento.orcamento_ai.service.TransacaoService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.context.annotation.Import;

import java.math.BigDecimal;
import java.time.LocalDate;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

@DataJpaTest
@Import(TransacaoService.class)
class TransacaoServiceTest {

    @Autowired
    private TransacaoService service;

    @Test
    void normalizaValorParaDuasCasasEDataAtualQuandoOmitida() {
        Transacao transacao = transacao("Mercado", "50", TipoTransacao.DESPESA);

        Transacao salva = service.salvar(transacao);

        assertThat(salva.getValor()).isEqualByComparingTo("50.00");
        assertThat(salva.getData()).isEqualTo(LocalDate.now());
        assertThat(salva.getDescricao()).isEqualTo("Mercado");
    }

    @Test
    void mesmaChaveRetornaAOperacaoOriginalSemDuplicar() {
        Transacao primeira = transacao("Mercado", "50", TipoTransacao.DESPESA);
        primeira.setChaveIdempotencia("pedido-1");

        Transacao segunda = transacao("Mercado", "50.00", TipoTransacao.DESPESA);
        segunda.setChaveIdempotencia("pedido-1");

        Transacao salva = service.salvar(primeira);
        Transacao repetida = service.salvar(segunda);

        assertThat(repetida.getId()).isEqualTo(salva.getId());
        assertThat(service.listarTodas()).hasSize(1);
    }

    @Test
    void mesmaChaveComPayloadDiferenteERejeitada() {
        Transacao primeira = transacao("Mercado", "50", TipoTransacao.DESPESA);
        primeira.setChaveIdempotencia("pedido-2");
        service.salvar(primeira);

        Transacao diferente = transacao("Aluguel", "50", TipoTransacao.DESPESA);
        diferente.setChaveIdempotencia("pedido-2");

        assertThatThrownBy(() -> service.salvar(diferente))
                .isInstanceOf(RegraNegocioException.class)
                .hasMessageContaining("idempotência");
    }

    @Test
    void calculaSaldoComPrecisaoDecimal() {
        service.salvar(transacao("Salário", "3200.00", TipoTransacao.RECEITA));
        service.salvar(transacao("Mercado", "45.90", TipoTransacao.DESPESA));

        assertThat(service.calcularSaldo()).isEqualByComparingTo("3154.10");
    }

    @Test
    void rejeitaValorComMaisDeDuasCasas() {
        assertThatThrownBy(() -> service.salvar(transacao("Teste", "10.999", TipoTransacao.DESPESA)))
                .isInstanceOf(RegraNegocioException.class)
                .hasMessageContaining("duas casas");
    }

    @Test
    void rejeitaDataFutura() {
        Transacao transacao = transacao("Futuro", "10.00", TipoTransacao.DESPESA);
        transacao.setData(LocalDate.now().plusDays(1));

        assertThatThrownBy(() -> service.salvar(transacao))
                .isInstanceOf(RegraNegocioException.class)
                .hasMessageContaining("futuro");
    }

    @Test
    void rejeitaCamposObrigatoriosAusentes() {
        assertThatThrownBy(() -> service.salvar(new Transacao()))
                .isInstanceOf(RegraNegocioException.class)
                .hasMessageContaining("descrição");
    }

    private Transacao transacao(String descricao, String valor, TipoTransacao tipo) {
        Transacao transacao = new Transacao();
        transacao.setDescricao(descricao);
        transacao.setValor(new BigDecimal(valor));
        transacao.setTipo(tipo);
        transacao.setCategoria(tipo == TipoTransacao.RECEITA
                ? CategoriaTransacao.RENDA
                : CategoriaTransacao.ALIMENTACAO);
        transacao.setChaveIdempotencia("teste-" + descricao);
        return transacao;
    }
}
