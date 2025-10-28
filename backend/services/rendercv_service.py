import datetime
from pathlib import Path
from typing import List
from pydantic import ValidationError
from rendercv import create_a_pdf_from_a_python_dictionary, create_a_typst_file_from_a_python_dictionary
from rendercv.renderer import render_pngs_from_typst
from rendercv.data.models import RenderCVDataModel
from models import (
    Experience,
    Project
)
from services import ProfileData


class RenderCVService(object):
    def __init__(self):
        self.output_dir = Path.cwd() / "data" / "generated"

    def data_to_model(self, profile: ProfileData, experiences: List[Experience], projects: List[Project]):
        rendercv_dict = {
            "cv": {
                "name": profile.personal['full_name'],
                "email": profile.personal['email'],
                "location": profile.personal['location'],
                "sections": {}
            },
            "design": {
                "theme": "engineeringresumes"
            }
        }

        experiences_sections = []
        for exp in experiences:
            experiences_sections.append(
                {
                    "company": exp.company,
                    "position": exp.position,
                }
            )

        if len(experiences_sections) != 0:
            rendercv_dict['cv']['sections']['experience'] = experiences_sections

        projects_sections = []
        for proj in projects:
            projects_sections.append(
                {
                    "name": proj.title,
                    "summary": proj.description,
                }
            )

        if len(projects_sections) != 0:
            rendercv_dict['cv']['sections']['projects'] = projects_sections


        try:
            validated_data_object = RenderCVDataModel.model_validate(rendercv_dict)

            return validated_data_object
        except ValidationError as e:
            print(f"Data Validation Failed: {e}")

    def build(self, rendercv_dict):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_path = self.output_dir / f"cv_{timestamp}.pdf"
        typst_path = self.output_dir / f"cv_{timestamp}.typ"

        erros = create_a_pdf_from_a_python_dictionary(rendercv_dict, Path(pdf_path))
        if erros is not None:
            print(f'Erros: {erros}')
            return erros
        
        erros = create_a_typst_file_from_a_python_dictionary(rendercv_dict, Path(typst_path))
        if erros is not None:
            print(f'Erros: {erros}')
            return erros
        
        pngs_paths = render_pngs_from_typst(Path(typst_path))

        return pdf_path, pngs_paths