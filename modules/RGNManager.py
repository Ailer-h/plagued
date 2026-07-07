from random import randint

class RNGManager:

    @staticmethod
    def getBoolEvent(percentage: float) -> bool:
        
        if percentage < 0:
            raise ValueError("Negative percentages do not exist.")

        if percentage >= 1:
            return True
        
        percentage_figure: int = percentage * 100

        return percentage_figure >= randint(1, 100)