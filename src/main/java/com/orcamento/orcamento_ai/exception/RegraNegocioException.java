package com.orcamento.orcamento_ai.exception;

/** Erro esperado ao rejeitar uma operação de domínio. */
public class RegraNegocioException extends RuntimeException {

    public RegraNegocioException(String message) {
        super(message);
    }
}
