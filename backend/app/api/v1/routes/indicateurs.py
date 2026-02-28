"""Routes Indicateurs (M14) : CA, taux horaire, impayés, occupation."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import CurrentUser, SessionDep
from app.services.indicateurs_service import (
    get_ca_periode,
    get_impayes,
    get_occupation_periode,
    get_taux_horaire,
)

router = APIRouter(prefix="/indicateurs", tags=["indicateurs"])


@router.get("", response_model=dict)
def get_indicateurs(
    db: SessionDep,
    current_user: CurrentUser,
    date_debut: Annotated[datetime, Query(description="Début de période")],
    date_fin: Annotated[datetime, Query(description="Fin de période")],
    praticien_id: int | None = Query(None, description="Filtre par praticien"),
):
    """
    Tableau de bord : CA, taux horaire, occupation (RDV honorés), liste des impayés.
    """
    ca = get_ca_periode(db, date_debut, date_fin, praticien_id)
    taux = get_taux_horaire(db, date_debut, date_fin, praticien_id)
    occupation = get_occupation_periode(db, date_debut, date_fin, praticien_id)
    impayes = get_impayes(db)
    if praticien_id is not None:
        from app.models.traitement_realise import TraitementRealise
        patient_ids_praticien = {
            r.patient_id for r in db.query(TraitementRealise.patient_id).filter(
                TraitementRealise.praticien_id == praticien_id
            ).distinct().all()
        }
        impayes = [i for i in impayes if i["patient_id"] in patient_ids_praticien]
    return {
        "ca": float(ca),
        "taux_horaire": taux,
        "occupation": occupation,
        "impayes": impayes,
    }
