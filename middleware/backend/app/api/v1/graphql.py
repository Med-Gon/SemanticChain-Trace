import strawberry
from typing import List
from app.core.knowledge_graph import kg_service

@strawberry.type
class HarvestNode:
    id: str
    batch_id: str
    farm: str
    quality_score: float

@strawberry.type
class Query:
    @strawberry.field
    def harvests(self) -> List[HarvestNode]:
        """
        F6.4: API GraphQL pour le frontend.
        Permet de récupérer les récoltes du Knowledge Graph de façon flexible.
        """
        data = kg_service.get_harvests()
        return [
            HarvestNode(
                id=h['id'],
                batch_id=h['batch_id'],
                farm=h['farm'],
                quality_score=h['quality_score']
            ) for h in data
        ]

schema = strawberry.Schema(query=Query)
