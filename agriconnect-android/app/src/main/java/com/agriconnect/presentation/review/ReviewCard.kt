package com.agriconnect.presentation.review

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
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

// Stub UI model
data class ReviewUiModel(
    val id: String,
    val customerName: String,
    val rating: Int,
    val text: String,
    val date: String
)

@Composable
fun ReviewCard(review: ReviewUiModel) {
    Card(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(1.dp)
    ) {
        Row(modifier = Modifier.padding(16.dp)) {
            // Avatar circle
            Box(
                modifier = Modifier
                    .size(40.dp)
                    .background(Color(0xFFE8F5E9), CircleShape),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = review.customerName.firstOrNull()?.toString()?.uppercase() ?: "A",
                    color = Color(0xFF2E7D32),
                    fontWeight = FontWeight.Bold
                )
            }
            
            Spacer(modifier = Modifier.width(16.dp))
            
            Column {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(review.customerName, fontWeight = FontWeight.Bold, fontSize = 16.sp)
                    Spacer(modifier = Modifier.width(8.dp))
                    Text("Verified Purchase", color = Color(0xFF4CAF50), fontSize = 10.sp, 
                         modifier = Modifier.background(Color(0xFFE8F5E9)).padding(horizontal = 4.dp, vertical = 2.dp))
                }
                
                Row(modifier = Modifier.padding(vertical = 4.dp)) {
                    for (i in 1..5) {
                        Icon(
                            imageVector = Icons.Filled.Star,
                            contentDescription = null,
                            tint = if (i <= review.rating) Color(0xFFFFC107) else Color.LightGray,
                            modifier = Modifier.size(14.dp)
                        )
                    }
                }
                
                if (review.text.isNotBlank()) {
                    Text(review.text, color = Color.DarkGray, fontSize = 14.sp, modifier = Modifier.padding(vertical = 8.dp))
                }
                
                Text(review.date, color = Color.Gray, fontSize = 12.sp)
            }
        }
    }
}
