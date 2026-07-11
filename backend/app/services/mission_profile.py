class MissionProfile:
    """
    Defines essential products for supported missions to improve recommendation quality.
    """
    
    PROFILES = {
        "hostel": [
            "mattress",
            "pillow",
            "bedsheet",
            "bucket",
            "water bottle",
            "mug",
            "study lamp",
            "chair"
        ],
        "running": [
            "running shoes",
            "sports bottle",
            "fitness tracker",
            "protein",
            "shorts",
            "socks"
        ],
        "wfh": [
            "office chair",
            "desk",
            "monitor",
            "keyboard",
            "mouse",
            "webcam"
        ],
        "diwali": [
            "diyas",
            "lights",
            "decorations",
            "serving bowls",
            "gift boxes"
        ]
    }

    @classmethod
    def get_essential_products(cls, mission_keywords: list) -> list:
        """
        Returns a list of essential products for the given mission keywords.
        """
        essentials = set()
        keywords_lower = [kw.lower() for kw in mission_keywords]
        
        if any("hostel" in kw or "student" in kw or "dorm" in kw for kw in keywords_lower):
            essentials.update(cls.PROFILES["hostel"])
            
        if any("running" in kw or "run" in kw or "fitness" in kw for kw in keywords_lower):
            essentials.update(cls.PROFILES["running"])
            
        if any("wfh" in kw or "office" in kw or "work" in kw for kw in keywords_lower):
            essentials.update(cls.PROFILES["wfh"])
            
        if any("diwali" in kw or "party" in kw or "festival" in kw for kw in keywords_lower):
            essentials.update(cls.PROFILES["diwali"])
            
        return list(essentials)
