package com.orcamento.orcamento_ai.exception;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.http.converter.HttpMessageNotReadableException;

@RestControllerAdvice
public class GlobalExceptionHandler {

    public record ErroResposta(String codigo, String mensagem) {
    }

    @ExceptionHandler(RegraNegocioException.class)
    public ResponseEntity<ErroResposta> tratarRegraNegocio(RegraNegocioException e) {
        return ResponseEntity.badRequest()
                .body(new ErroResposta("REGRA_NEGOCIO", e.getMessage()));
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    public ResponseEntity<ErroResposta> tratarRequisicaoInvalida(HttpMessageNotReadableException e) {
        return ResponseEntity.badRequest()
                .body(new ErroResposta(
                        "REQUISICAO_INVALIDA",
                        "O corpo da requisição contém JSON, enum ou data inválidos."
                ));
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErroResposta> tratarErroGeral(Exception e) {
        return ResponseEntity
                .status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(new ErroResposta(
                        "ERRO_INTERNO",
                        "Não foi possível concluir a operação. Consulte os logs da aplicação."
                ));
    }
}
