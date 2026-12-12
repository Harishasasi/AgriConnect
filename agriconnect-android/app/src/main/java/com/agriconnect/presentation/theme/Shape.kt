package com.agriconnect.presentation.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Shapes
import androidx.compose.ui.unit.dp

val AgriShapes = Shapes(
    // Small: chips, badges, small buttons
    small = RoundedCornerShape(8.dp),
    // Medium: cards, dialogs, text fields
    medium = RoundedCornerShape(16.dp),
    // Large: bottom sheets, large cards
    large = RoundedCornerShape(24.dp),
    // Extra large: full-screen bottom sheets
    extraLarge = RoundedCornerShape(topStart = 32.dp, topEnd = 32.dp),
)
