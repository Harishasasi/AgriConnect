package com.agriconnect.presentation.common

import androidx.compose.animation.core.*
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.agriconnect.presentation.theme.*

/**
 * AgriCard: Elevated card with optional hover-lift effect on click.
 */
@Composable
fun AgriCard(
    modifier: Modifier = Modifier,
    onClick: (() -> Unit)? = null,
    elevation: Dp = 4.dp,
    backgroundColor: Color = MaterialTheme.colorScheme.surface,
    content: @Composable ColumnScope.() -> Unit,
) {
    Card(
        modifier = modifier
            .then(if (onClick != null) Modifier.clickable { onClick() } else Modifier),
        shape = MaterialTheme.shapes.medium,
        colors = CardDefaults.cardColors(containerColor = backgroundColor),
        elevation = CardDefaults.cardElevation(
            defaultElevation = elevation,
            pressedElevation = elevation / 2,
            hoveredElevation = elevation * 1.5f,
        ),
        content = content,
    )
}

/**
 * Shimmer loading placeholder box.
 * Use in skeleton loaders while data is fetching.
 */
@Composable
fun ShimmerBox(
    modifier: Modifier = Modifier,
    shape: androidx.compose.ui.graphics.Shape = MaterialTheme.shapes.medium,
) {
    val shimmerColors = listOf(
        NeutralGray200,
        NeutralGray100,
        NeutralGray200,
    )
    val transition = rememberInfiniteTransition(label = "shimmer")
    val translateAnim by transition.animateFloat(
        initialValue = 0f,
        targetValue = 1000f,
        animationSpec = infiniteRepeatable(
            animation = tween(durationMillis = 1200, easing = LinearEasing),
            repeatMode = RepeatMode.Restart,
        ),
        label = "shimmer_translate",
    )
    Box(
        modifier = modifier.background(
            brush = Brush.linearGradient(
                colors = shimmerColors,
                start = Offset(translateAnim - 1000f, 0f),
                end = Offset(translateAnim, 0f),
            ),
            shape = shape,
        )
    )
}

/**
 * Skeleton loader for a ProductCard.
 */
@Composable
fun ProductCardSkeleton(modifier: Modifier = Modifier) {
    AgriCard(modifier = modifier.width(180.dp)) {
        Column {
            ShimmerBox(modifier = Modifier.fillMaxWidth().height(140.dp), shape = MaterialTheme.shapes.medium)
            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                ShimmerBox(modifier = Modifier.fillMaxWidth(0.8f).height(14.dp))
                ShimmerBox(modifier = Modifier.fillMaxWidth(0.5f).height(12.dp))
                ShimmerBox(modifier = Modifier.fillMaxWidth(0.4f).height(18.dp))
            }
        }
    }
}

/**
 * Skeleton for stat cards on dashboard.
 */
@Composable
fun StatCardSkeleton(modifier: Modifier = Modifier) {
    AgriCard(modifier = modifier) {
        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            ShimmerBox(modifier = Modifier.size(32.dp), shape = MaterialTheme.shapes.small)
            ShimmerBox(modifier = Modifier.fillMaxWidth(0.6f).height(28.dp))
            ShimmerBox(modifier = Modifier.fillMaxWidth(0.8f).height(12.dp))
        }
    }
}
