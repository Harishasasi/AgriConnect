package com.agriconnect.presentation.common

import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.scale
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp

@Composable
fun DeliveryStatusStepper(currentStatusStr: String) {
    val statuses = listOf("placed", "preparing", "packed", "out_for_delivery", "delivered")
    val currentIndex = statuses.indexOf(currentStatusStr).coerceAtLeast(0)

    val steps = listOf(
        "Order Placed",
        "Preparing",
        "Packed",
        "Out for Delivery",
        "Delivered"
    )

    val farmerGreen = Color(0xFF4CAF50)
    val farmerGreenLight = Color(0x4D4CAF50)
    val textPrimary = Color.Black
    val textMuted = Color.Gray

    Column(modifier = Modifier.padding(vertical = 16.dp)) {
        steps.forEachIndexed { index, label ->
            val isDone = currentIndex >= index
            val isActive = currentIndex == index

            Row(verticalAlignment = Alignment.Top, modifier = Modifier.fillMaxWidth()) {
                Column(horizontalAlignment = Alignment.CenterHorizontally, modifier = Modifier.width(40.dp)) {
                    Box(contentAlignment = Alignment.Center, modifier = Modifier.size(32.dp)) {
                        if (isActive && !isDone) {
                            val infiniteTransition = rememberInfiniteTransition()
                            val scale by infiniteTransition.animateFloat(
                                initialValue = 0.8f,
                                targetValue = 1.4f,
                                animationSpec = infiniteRepeatable(animation = tween(1000))
                            )
                            Canvas(Modifier.size(32.dp).scale(scale)) {
                                drawCircle(farmerGreenLight)
                            }
                        }
                        
                        Canvas(Modifier.size(24.dp)) {
                            val color = if (isDone || isActive) farmerGreen else Color.LightGray
                            if (isDone || isActive) {
                                drawCircle(color)
                            } else {
                                drawCircle(color, style = Stroke(width = 2.dp.toPx()))
                            }
                            
                            if (isDone) {
                                val path = Path().apply {
                                    moveTo(size.width * 0.3f, size.height * 0.5f)
                                    lineTo(size.width * 0.45f, size.height * 0.65f)
                                    lineTo(size.width * 0.7f, size.height * 0.35f)
                                }
                                drawPath(
                                    path = path,
                                    color = Color.White,
                                    style = Stroke(
                                        width = 2.dp.toPx(),
                                        cap = StrokeCap.Round,
                                        join = StrokeJoin.Round
                                    )
                                )
                            }
                        }
                    }

                    if (index < steps.size - 1) {
                        val progress = if (currentIndex > index) 1f else 0f
                        val animatedProgress by animateFloatAsState(progress, animationSpec = tween(500))
                        Canvas(Modifier.width(2.dp).height(40.dp)) {
                            drawRect(Color.LightGray)
                            drawRect(
                                farmerGreen,
                                size = Size(2.dp.toPx(), size.height * animatedProgress)
                            )
                        }
                    }
                }

                Spacer(modifier = Modifier.width(16.dp))
                
                Text(
                    text = label,
                    style = MaterialTheme.typography.bodyMedium,
                    color = if (isDone || isActive) textPrimary else textMuted,
                    modifier = Modifier.padding(top = 6.dp)
                )
            }
        }
    }
}
