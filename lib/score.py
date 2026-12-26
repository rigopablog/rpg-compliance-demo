"""Explainable fraud scores for public labeled datasets.

PaySim scores ignore balance columns. Those fields leak the label because
fraudulent transfers are cancelled in the published file.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

PAYSIM_RULE_VERSION = "paysim-rules-v1-no-balance-leak"
IEEE_RULE_VERSION = "ieee-cis-rules-v1"
PAYSIM_FLAG_AT = 50.0
IEEE_FLAG_AT = 40.0


def _clip_score(values: np.ndarray) -> np.ndarray:
    return np.clip(values, 0, 100).round(3)


def score_paysim(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    score = np.zeros(len(out), dtype=float)

    transfer = out["type"].eq("TRANSFER").to_numpy()
    cash_out = out["type"].eq("CASH_OUT").to_numpy()
    amount = out["amount"].to_numpy(dtype=float)
    flagged = out["isFlaggedFraud"].eq(1).to_numpy()
    dest_customer = out["nameDest"].astype(str).str.startswith("C").to_numpy()

    score += np.where(transfer, 35, 0)
    score += np.where(cash_out, 25, 0)
    score += np.minimum(40, amount / 25000.0)
    score += np.where(flagged, 25, 0)
    score += np.where(dest_customer, 10, 0)
    out["fraudScore"] = _clip_score(score)
    out["predictedFraud"] = out["fraudScore"] >= PAYSIM_FLAG_AT
    out["label"] = np.where(out["isFraud"].eq(1), "fraud", "non-fraud")
    out["ruleVersion"] = PAYSIM_RULE_VERSION
    tipo = np.where(transfer | cash_out, "tipo_" + out["type"].str.lower(), "")
    monto = np.where(amount >= 200000, "monto_sobre_200000", np.where(amount >= 100000, "monto_sobre_100000", ""))
    negocio = np.where(flagged, "regla_negocio_200000", "")
    destino = np.where(dest_customer, "destino_cliente", "")
    joined = (
        pd.Series(tipo, index=out.index)
        + "|"
        + pd.Series(monto, index=out.index)
        + "|"
        + pd.Series(negocio, index=out.index)
        + "|"
        + pd.Series(destino, index=out.index)
    )
    out["indicators"] = (
        joined.str.replace(r"\|+", "|", regex=True).str.strip("|").replace("", "sin_indicador_fuerte")
    )
    return out


def score_ieee(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    score = np.zeros(len(out), dtype=float)
    product = out["ProductCD"].astype(str)
    amount = out["TransactionAmt"].fillna(0).to_numpy(dtype=float)
    card6 = out["card6"].astype(str) if "card6" in out.columns else pd.Series([""] * len(out))
    p_email = out["P_emaildomain"] if "P_emaildomain" in out.columns else pd.Series([None] * len(out))
    r_email = out["R_emaildomain"] if "R_emaildomain" in out.columns else pd.Series([None] * len(out))
    c1 = out["C1"].fillna(0) if "C1" in out.columns else pd.Series([0] * len(out))
    d1 = out["D1"].fillna(999) if "D1" in out.columns else pd.Series([999] * len(out))

    score += np.where(product.eq("C"), 30, 0)
    score += np.where(product.isin(["H", "S"]), 12, 0)
    score += np.minimum(25, amount / 40.0)
    score += np.where(card6.eq("credit"), 10, 0)
    mismatch = r_email.notna() & p_email.notna() & (p_email.astype(str) != r_email.astype(str))
    score += np.where(mismatch, 15, 0)
    score += np.where(c1.to_numpy(dtype=float) >= 10, 10, 0)
    score += np.where(d1.to_numpy(dtype=float) <= 1, 8, 0)

    out["fraudScore"] = _clip_score(score)
    out["predictedFraud"] = out["fraudScore"] >= IEEE_FLAG_AT
    out["label"] = np.where(out["isFraud"].eq(1), "fraud", "non-fraud")
    out["ruleVersion"] = IEEE_RULE_VERSION
    producto = np.where(product.eq("C"), "producto_C", np.where(product.isin(["H", "S"]), "producto_" + product, ""))
    monto = np.where(amount >= 200, "monto_alto", "")
    tarjeta = np.where(card6.eq("credit"), "tarjeta_credito", "")
    correo = np.where(mismatch, "correo_distinto", "")
    conteo = np.where(c1.to_numpy(dtype=float) >= 10, "conteo_C1_alto", "")
    reciente = np.where(d1.to_numpy(dtype=float) <= 1, "cuenta_reciente", "")
    joined = (
        pd.Series(producto, index=out.index)
        + "|"
        + pd.Series(monto, index=out.index)
        + "|"
        + pd.Series(tarjeta, index=out.index)
        + "|"
        + pd.Series(correo, index=out.index)
        + "|"
        + pd.Series(conteo, index=out.index)
        + "|"
        + pd.Series(reciente, index=out.index)
    )
    out["indicators"] = (
        joined.str.replace(r"\|+", "|", regex=True).str.strip("|").replace("", "sin_indicador_fuerte")
    )
    return out


def confusion(labels: pd.Series, predicted: pd.Series) -> dict[str, Any]:
    fraud = labels.eq("fraud")
    flag = predicted.astype(bool)
    tp = int((flag & fraud).sum())
    fp = int((flag & ~fraud).sum())
    fn = int((~flag & fraud).sum())
    tn = int((~flag & ~fraud).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "rows": int(len(labels)),
        "fraud": int(fraud.sum()),
        "nonFraud": int((~fraud).sum()),
        "predictedFraud": int(flag.sum()),
        "predictedNonFraud": int((~flag).sum()),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": round(precision, 6),
        "recall": round(recall, 6),
    }
