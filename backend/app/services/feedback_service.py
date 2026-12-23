class FeedbackService:
    def validate(self, rating, comment):
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            raise ValueError("RATING_INVALID")
        if comment is not None and len(comment) > 1000:
            raise ValueError("COMMENT_TOO_LONG")
        return True
