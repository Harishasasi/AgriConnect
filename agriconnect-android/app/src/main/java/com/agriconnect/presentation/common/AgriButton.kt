package com.agriconnect.presentation.common

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.agriconnect.presentation.theme.*

// ─── AgriButton ───────────────────────────────────────────────────────────
/**
 * Primary button with press-scale animation.
 *
 * Variants: primary (filled), secondary (tonal), outline, ghost, danger
 */
@Composable
fun AgriButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    variant: AgriButtonVariant = AgriButtonVariant.Primary,
    size: AgriButtonSize = AgriButtonSize.Medium,
    leadingIcon: ImageVector? = null,
    isLoading: Boolean = false,
    enabled: Boolean = true,
) {
    val interactionSource = remember { MutableInteractionSource() }
    val isPressed by interactionSource.collectIsPressedAsState()
    val scale by animateFloatAsState(if (isPressed && enabled) 0.97f else 1f, label = "btn_scale")

    val (containerColor, contentColor) = when (variant) {
        AgriButtonVariant.Primary  -> FarmerGreen to Color.White
        AgriButtonVariant.Secondary -> HarvestGold to Color.White
        AgriButtonVariant.Outline  -> Color.Transparent to FarmerGreen
        AgriButtonVariant.Ghost    -> Color.Transparent to TextSecondary
        AgriButtonVariant.Danger   -> ErrorRed to Color.White
    }

    val (paddingH, paddingV, fontSize) = when (size) {
        AgriButtonSize.Small  -> Triple(16.dp, 8.dp, 13.sp)
        AgriButtonSize.Medium -> Triple(24.dp, 14.dp, 15.sp)
        AgriButtonSize.Large  -> Triple(32.dp, 18.dp, 17.sp)
    }

    val buttonContent: @Composable RowScope.() -> Unit = {
        if (isLoading) {
            CircularProgressIndicator(
                modifier = Modifier.size(18.dp),
                color = contentColor,
                strokeWidth = 2.dp,
            )
        } else {
            if (leadingIcon != null) {
                Icon(
                    imageVector = leadingIcon,
                    contentDescription = null,
                    modifier = Modifier.size(18.dp),
                    tint = contentColor,
                )
                Spacer(Modifier.width(8.dp))
            }
            Text(
                text = text,
                fontSize = fontSize,
                fontWeight = FontWeight.SemiBold,
                fontFamily = NunitoFamily,
                color = contentColor,
            )
        }
    }

    when (variant) {
        AgriButtonVariant.Outline -> OutlinedButton(
            onClick = onClick,
            modifier = modifier.scale(scale).height(IntrinsicSize.Min),
            enabled = enabled && !isLoading,
            interactionSource = interactionSource,
            contentPadding = PaddingValues(horizontal = paddingH, vertical = paddingV),
            content = buttonContent,
        )
        else -> Button(
            onClick = onClick,
            modifier = modifier.scale(scale),
            enabled = enabled && !isLoading,
            interactionSource = interactionSource,
            colors = ButtonDefaults.buttonColors(
                containerColor = containerColor,
                contentColor = contentColor,
                disabledContainerColor = NeutralGray300,
                disabledContentColor = NeutralGray500,
            ),
            contentPadding = PaddingValues(horizontal = paddingH, vertical = paddingV),
            content = buttonContent,
        )
    }
}

enum class AgriButtonVariant { Primary, Secondary, Outline, Ghost, Danger }
enum class AgriButtonSize { Small, Medium, Large }
