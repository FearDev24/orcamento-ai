package com.orcamento.orcamento_ai.service;

import com.orcamento.orcamento_ai.model.Transacao;
import com.orcamento.orcamento_ai.repository.TransacaoRepository;
import org.springframework.stereotype.Service;
import com.orcamento.orcamento_ai.model.TipoTransacao;
import com.orcamento.orcamento_ai.exception.RegraNegocioException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.util.List;

@Service
public class TransacaoService {

    private final TransacaoRepository repository;

    public TransacaoService(TransacaoRepository repository) {
        this.repository = repository;
    }

    public Transacao salvar(Transacao transacao) {
        validar(transacao);
        return repository.save(transacao);
    }

    private void validar(Transacao transacao) {
        if (transacao == null) {
            throw new RegraNegocioException("A transação é obrigatória.");
        }

        String descricao = transacao.getDescricao() == null
                ? ""
                : transacao.getDescricao().trim();
        if (descricao.isBlank()) {
            throw new RegraNegocioException("A descrição é obrigatória.");
        }
        if (descricao.length() > 160) {
            throw new RegraNegocioException("A descrição deve ter no máximo 160 caracteres.");
        }
        if (transacao.getValor() == null || transacao.getValor().signum() <= 0) {
            throw new RegraNegocioException("O valor deve ser maior que zero.");
        }
        try {
            transacao.setValor(transacao.getValor().setScale(2, RoundingMode.UNNECESSARY));
        } catch (ArithmeticException ex) {
            throw new RegraNegocioException("O valor deve ter no máximo duas casas decimais.");
        }
        if (transacao.getTipo() == null) {
            throw new RegraNegocioException("O tipo da transação é obrigatório.");
        }
        if (transacao.getCategoria() == null) {
            throw new RegraNegocioException("A categoria da transação é obrigatória.");
        }
        if (transacao.getData() == null) {
            transacao.setData(LocalDate.now());
        }
        if (transacao.getData().isAfter(LocalDate.now())) {
            throw new RegraNegocioException("A data da transação não pode estar no futuro.");
        }
        transacao.setDescricao(descricao);
    }

    public List<Transacao> listarTodas() {
        return repository.findAll();
    }

    public BigDecimal calcularSaldo() {
        return repository.findAll()
                    .stream()
                    .map(transacao -> {
                        if (transacao.getTipo() == TipoTransacao.RECEITA) {
                            return transacao.getValor();
                        }

                        return transacao.getValor().negate();
                    })
                    .reduce(BigDecimal.ZERO, BigDecimal::add);
        }
    }



