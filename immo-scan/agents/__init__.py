"""Couche agents Langchain au-dessus des skills immo-scan.

Deux orchestrations d'un même problème (analyse immobilière à partir d'une adresse) :
- ``supervisor`` : agent master qui délègue à 5 sous-agents exposés comme outils ;
- ``graph``      : StateGraph déterministe (geocode → 5 workers en parallèle → synthèse).
"""
