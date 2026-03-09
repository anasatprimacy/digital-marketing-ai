from app.api.schemas import TopicResponse

class TrendDetectionService:
    @staticmethod
    async def get_current_trends(count: int = 5) -> list[dict]:
        """Detect current high-engagement topics."""
        # Simulated trend pulling logic
        return [{"keyword": f"trend_{i}", "engagement": 100 - i} for i in range(count)]

    @staticmethod
    async def suggest_topics(query: str = None, count: int = 5) -> list[TopicResponse]:
        """Generate topic suggestions to review before full drafting."""
        trends = await TrendDetectionService.get_current_trends(count)
        
        results = []
        for idx, t in enumerate(trends):
            results.append(TopicResponse(
                id=idx+1,
                theme=t["keyword"] if not query else f"{query} - {t['keyword']}",
                description=f"Generated from latest engagement metrics around {t['keyword']}",
                engagement_prediction=t["engagement"]
            ))
        return results

trend_detection_service = TrendDetectionService()
