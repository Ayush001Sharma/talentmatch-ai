"""
Export service.
"""

import io
import uuid
from typing import Any

import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import NotFoundError, TalentMatchException
from app.repositories.result import ResultRepository
from app.schemas.export import ExportFormat


class ExportService:
    """
    Business logic for preparing and generating export files.
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.result_repo = ResultRepository(session)

    async def _prepare_data(self, screening_id: uuid.UUID) -> list[dict[str, Any]]:
        """
        Load ranked candidates and prepare flat data for export.
        """
        # Fetch results with eager-loaded candidates
        results = await self.result_repo.get_by_screening_id(screening_id, offset=0, limit=10000)
        if not results:
            raise NotFoundError(f"No results found for screening {screening_id}")

        data = []
        for res in results:
            candidate = res.candidate
            if not candidate:
                continue
                
            data.append({
                "Rank": res.rank,
                "Candidate Name": candidate.full_name,
                "Email": candidate.email,
                "Phone": candidate.phone or "N/A",
                "Recommendation": res.recommendation.replace("_", " ").title(),
                "Composite Score": f"{res.composite_score:.2f}",
                "Semantic Score": f"{res.semantic_score:.2f}",
                "Keyword Score": f"{res.keyword_score:.2f}",
                "Experience Score": f"{res.experience_score:.2f}",
                "Experience Years": candidate.total_experience_years,
                "Education": candidate.education or "N/A",
                "Matched Skills": ", ".join(res.matched_skills),
                "Missing Skills": ", ".join(res.missing_skills),
            })
            
        return data

    async def generate_export(self, screening_id: uuid.UUID, format_type: ExportFormat) -> bytes:
        """
        Prepare data and delegate to pandas (the export infrastructure) 
        to generate the binary file.
        """
        data = await self._prepare_data(screening_id)
        
        try:
            df = pd.DataFrame(data)
            
            # Delegate to Pandas infrastructure
            if format_type == "csv":
                csv_buffer = io.StringIO()
                df.to_csv(csv_buffer, index=False)
                return csv_buffer.getvalue().encode('utf-8')
                
            elif format_type == "excel":
                excel_buffer = io.BytesIO()
                # Requires openpyxl installed
                with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name='Candidates')
                return excel_buffer.getvalue()
                
            else:
                raise TalentMatchException(f"Unsupported export format: {format_type}")
                
        except Exception as e:
            raise TalentMatchException(f"Failed to generate {format_type} export: {e}") from e
