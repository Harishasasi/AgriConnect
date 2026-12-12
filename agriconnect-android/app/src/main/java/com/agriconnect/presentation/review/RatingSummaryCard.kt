package com.agriconnect.presentation.review

import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun RatingSummaryCard(avgRating: Float, totalReviews: Int, distribution: Map<Int, Int>) {
    Card(
        modifier = Modifier.fillMaxWidth().padding(16.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(2.dp)
    ) {
        Row(modifier = Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
            // Left: Average Rating
            Column(horizontalAlignment = Alignment.CenterHorizontally, modifier = Modifier.weight(1f)) {
                Text(avgRating.toString(), fontSize = 48.sp, fontWeight = FontWeight.Bold, color = Color(0xFFFFC107))
                Row {
                    for (i in 1..5) {
                        Icon(
                            imageVector = Icons.Filled.Star,
                            contentDescription = null,
                            tint = if (i <= avgRating.toInt()) Color(0xFFFFC107) else Color.LightGray,
                            modifier = Modifier.size(16.dp)
                        )
                    }
                }
                Text("$totalReviews reviews", color = Color.Gray, fontSize = 12.sp, modifier = Modifier.padding(top = 4.dp))
            }
            
            // Right: Distribution Bars
            Column(modifier = Modifier.weight(2f)) {
                for (star in 5 downTo 1) {
                    val count = distribution[star] ?: 0
                    val progress = if (totalReviews > 0) count.toFloat() / totalReviews.toFloat() else 0f
                    
                    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
                        Text("$star", fontSize = 12.sp, modifier = Modifier.width(12.dp))
                        Icon(Icons.Filled.Star, contentDescription = null, tint = Color.Gray, modifier = Modifier.size(12.dp))
                        Spacer(modifier = Modifier.width(8.dp))
                        LinearProgressIndicator(
                            progress = progress,
                            modifier = Modifier.weight(1f).height(8.dp),
                            color = Color(0xFFFFC107),
                            trackColor = Color(0xFFEEEEEE)
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(count.toString(), fontSize = 12.sp, color = Color.Gray, modifier = Modifier.width(24.dp))
                    }
                }
            }
        }
    }
}
