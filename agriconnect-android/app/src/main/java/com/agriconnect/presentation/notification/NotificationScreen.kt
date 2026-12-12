package com.agriconnect.presentation.notification

import androidx.compose.animation.core.*
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

// Stub data class for UI
data class NotificationUiModel(
    val id: String,
    val type: String,
    val title: String,
    val message: String,
    val timeAgo: String,
    val isRead: Boolean
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NotificationScreen(
    notifications: List<NotificationUiModel>,
    onMarkAllRead: () -> Unit,
    onNotificationClick: (String, String) -> Unit // id, type
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Notifications") },
                actions = {
                    TextButton(onClick = onMarkAllRead) {
                        Text("Mark all read", color = Color(0xFF4CAF50))
                    }
                }
            )
        }
    ) { padding ->
        if (notifications.isEmpty()) {
            Box(modifier = Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                Text("No notifications", color = Color.Gray)
            }
        } else {
            LazyColumn(modifier = Modifier.padding(padding).fillMaxSize()) {
                items(notifications) { notif ->
                    NotificationItem(
                        icon = when (notif.type) {
                            "order" -> Icons.Default.ShoppingCart
                            "payment" -> Icons.Default.Payments
                            "delivery" -> Icons.Default.LocalShipping
                            else -> Icons.Default.Notifications
                        },
                        title = notif.title,
                        message = notif.message,
                        timeAgo = notif.timeAgo,
                        isRead = notif.isRead,
                        onClick = { onNotificationClick(notif.id, notif.type) }
                    )
                }
            }
        }
    }
}

@Composable
fun NotificationItem(
    icon: ImageVector,
    title: String,
    message: String,
    timeAgo: String,
    isRead: Boolean,
    onClick: () -> Unit
) {
    val bgColor = if (isRead) Color.White else Color(0xFFF1F8E9) // Light green for unread
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .background(bgColor)
            .clickable(onClick = onClick)
            .padding(16.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Box(
            modifier = Modifier
                .size(48.dp)
                .background(if (isRead) Color.LightGray else Color(0xFF4CAF50), CircleShape),
            contentAlignment = Alignment.Center
        ) {
            Icon(icon, contentDescription = null, tint = Color.White)
        }
        Spacer(modifier = Modifier.width(16.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(title, fontWeight = if (isRead) FontWeight.Normal else FontWeight.Bold, fontSize = 16.sp)
            Text(message, color = Color.Gray, fontSize = 14.sp)
            Text(timeAgo, color = Color.LightGray, fontSize = 12.sp, modifier = Modifier.padding(top = 4.dp))
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NotificationBell(unreadCount: Int, onClick: () -> Unit) {
    // Shake animation if unreadCount > 0
    val infiniteTransition = rememberInfiniteTransition()
    val rotation by infiniteTransition.animateFloat(
        initialValue = if (unreadCount > 0) -10f else 0f,
        targetValue = if (unreadCount > 0) 10f else 0f,
        animationSpec = infiniteRepeatable(
            animation = tween(150, easing = LinearEasing),
            repeatMode = RepeatMode.Reverse
        )
    )

    BadgedBox(
        badge = {
            if (unreadCount > 0) {
                Badge(containerColor = Color.Red, contentColor = Color.White) {
                    Text(unreadCount.toString())
                }
            }
        },
        modifier = Modifier.rotate(rotation)
    ) {
        IconButton(onClick = onClick) {
            Icon(Icons.Default.Notifications, contentDescription = "Notifications")
        }
    }
}
