package com.orcamento.orcamento_ai.repository;

import com.orcamento.orcamento_ai.model.Transacao;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.Optional;

public interface TransacaoRepository
        extends JpaRepository<Transacao, Long> {

    Optional<Transacao> findByChaveIdempotencia(String chaveIdempotencia);
}
