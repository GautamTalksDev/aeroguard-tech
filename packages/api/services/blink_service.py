"""
Blink Service - Generates Solana Blink action cards
"""
import os
import json
from typing import Dict, Any, Optional
from datetime import datetime
from enum import Enum

class BlinkActionType(str, Enum):
    APPROVE_FREEZE = "approve_freeze"
    DONATE_MISSION = "donate_mission"

class BlinkService:
    def __init__(self):
        self.use_mock = os.getenv("SOLANA_MOCK", "true").lower() == "true"
        self.use_mock_solana = os.getenv("USE_MOCK_SOLANA", "true").lower() == "true"
    
    def generate_blink_payload(
        self,
        action_type: BlinkActionType,
        recipient: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate Blink payload for action card
        
        Args:
            action_type: Type of Blink action
            recipient: Optional recipient address
            metadata: Optional additional metadata
        
        Returns:
            Blink payload dictionary
        """
        blink_id = f"blink_{action_type.value}_{int(datetime.utcnow().timestamp())}"
        
        # Base Blink structure
        if action_type == BlinkActionType.APPROVE_FREEZE:
            title = "Approve Freeze Action"
            description = "Approve the freeze flow action for signal processing"
            action_label = "Approve Freeze"
            icon = "🛡️"
        elif action_type == BlinkActionType.DONATE_MISSION:
            title = "Donate to Mission"
            description = "Support the AeroGuard mission with a donation"
            action_label = "Donate"
            icon = "💰"
        else:
            title = "AeroGuard Action"
            description = "AeroGuard action card"
            action_label = "Execute"
            icon = "⚡"
        
        blink_payload = {
            "version": "1.0.0",
            "title": title,
            "description": description,
            "icon": icon,
            "action": {
                "type": action_type.value,
                "label": action_label,
                "recipient": recipient,
                "metadata": metadata or {}
            },
            "blink_id": blink_id,
            "url": f"https://blinks.solana.com/{blink_id}",
            "local_url": f"/blink-demo.html?blink_id={blink_id}",
            "created_at": datetime.utcnow().isoformat(),
            "mock": self.use_mock or self.use_mock_solana,
            "solana": {
                "network": "devnet" if self.use_mock else "mainnet-beta",
                "transaction": {
                    "type": "approve" if action_type == BlinkActionType.APPROVE_FREEZE else "transfer",
                    "amount": metadata.get("amount", 0) if metadata else 0,
                    "mint": metadata.get("mint", "SOL") if metadata else "SOL"
                }
            }
        }
        
        return blink_payload
    
    def generate_blink_html(
        self,
        blink_payload: Dict[str, Any]
    ) -> str:
        """
        Generate HTML for local Blink card display
        """
        action_type = blink_payload["action"]["type"]
        title = blink_payload["title"]
        description = blink_payload["description"]
        icon = blink_payload["icon"]
        blink_id = blink_payload["blink_id"]
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - AeroGuard Blink</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }}
        
        .blink-card {{
            background: white;
            border-radius: 24px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            max-width: 400px;
            width: 100%;
            padding: 40px;
            text-align: center;
            animation: slideUp 0.5s ease-out;
        }}
        
        @keyframes slideUp {{
            from {{
                opacity: 0;
                transform: translateY(30px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}
        
        .blink-icon {{
            font-size: 64px;
            margin-bottom: 20px;
            animation: pulse 2s ease-in-out infinite;
        }}
        
        @keyframes pulse {{
            0%, 100% {{
                transform: scale(1);
            }}
            50% {{
                transform: scale(1.1);
            }}
        }}
        
        .blink-title {{
            font-size: 28px;
            font-weight: 700;
            color: #1a1a1a;
            margin-bottom: 12px;
        }}
        
        .blink-description {{
            font-size: 16px;
            color: #666;
            margin-bottom: 32px;
            line-height: 1.5;
        }}
        
        .blink-action-button {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 16px 32px;
            font-size: 18px;
            font-weight: 600;
            cursor: pointer;
            width: 100%;
            transition: transform 0.2s, box-shadow 0.2s;
            margin-bottom: 16px;
        }}
        
        .blink-action-button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
        }}
        
        .blink-action-button:active {{
            transform: translateY(0);
        }}
        
        .blink-info {{
            background: #f5f5f5;
            border-radius: 12px;
            padding: 16px;
            margin-top: 24px;
            font-size: 14px;
            color: #666;
        }}
        
        .blink-id {{
            font-family: monospace;
            font-size: 12px;
            color: #999;
            margin-top: 12px;
        }}
        
        .mock-badge {{
            display: inline-block;
            background: #ffa500;
            color: white;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
            margin-top: 16px;
        }}
    </style>
</head>
<body>
    <div class="blink-card">
        <div class="blink-icon">{icon}</div>
        <h1 class="blink-title">{title}</h1>
        <p class="blink-description">{description}</p>
        
        <button class="blink-action-button" onclick="handleAction()">
            {blink_payload["action"]["label"]}
        </button>
        
        <div class="blink-info">
            <div><strong>Action Type:</strong> {action_type}</div>
            <div class="blink-id">Blink ID: {blink_id}</div>
        </div>
        
        {('<div class="mock-badge">MOCK MODE</div>' if blink_payload.get("mock") else '')}
    </div>
    
    <script>
        function handleAction() {{
            const actionType = '{action_type}';
            const blinkId = '{blink_id}';
            
            if (actionType === 'approve_freeze') {{
                alert('✅ Freeze action approved!\\n\\nIn production, this would execute the freeze_flow function call.');
            }} else if (actionType === 'donate_mission') {{
                alert('💰 Thank you for your donation!\\n\\nIn production, this would process a Solana transaction.');
            }}
            
            // Send action to parent window if in iframe
            if (window.parent !== window) {{
                window.parent.postMessage({{
                    type: 'blink_action',
                    action: actionType,
                    blink_id: blinkId
                }}, '*');
            }}
        }}
        
        // Listen for messages from parent
        window.addEventListener('message', function(event) {{
            if (event.data.type === 'blink_action') {{
                console.log('Blink action received:', event.data);
            }}
        }});
    </script>
</body>
</html>
"""
        return html

