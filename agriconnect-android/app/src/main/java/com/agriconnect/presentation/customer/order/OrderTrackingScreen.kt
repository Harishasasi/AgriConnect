package com.agriconnect.presentation.customer.order

import android.content.Intent
import android.net.Uri
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.tween
import androidx.compose.animation.slideInVertically
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavController
import com.agriconnect.presentation.common.DeliveryStatusStepper
import com.agriconnect.presentation.farmer.dashboard.UiState

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun OrderTrackingScreen(
    orderId: String,
    navController: NavController,
    viewModel: OrderTrackingViewModel = hiltViewModel()
) {
    val orderState by viewModel.orderState.collectAsState()
    val context = LocalContext.current

    Scaffold(
        topBar = { TopAppBar(title = { Text("Track Order") }) }
    ) { padding ->
        when (orderState) {
            is UiState.Loading -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = Color(0xFF4CAF50))
                }
            }
            is UiState.Success -> {
                val order = (orderState as UiState.Success).data
                Box(modifier = Modifier.fillMaxSize()) {
                    LazyColumn(modifier = Modifier.padding(padding).padding(horizontal = 16.dp)) {
                        item {
                            Spacer(modifier = Modifier.height(16.dp))
                            Text("Order ID: ${order.id}", color = Color.Gray)
                            Text("Amount: ₹${order.finalAmount}", fontWeight = FontWeight.Bold, fontSize = 20.sp)
                            Spacer(modifier = Modifier.height(24.dp))
                        }
                        
                        item {
                            Card(
                                modifier = Modifier.fillMaxWidth(),
                                colors = CardDefaults.cardColors(containerColor = Color.White),
                                elevation = CardDefaults.cardElevation(2.dp)
                            ) {
                                Column(modifier = Modifier.padding(16.dp)) {
                                    Text("Order Status", fontWeight = FontWeight.Bold)
                                    Spacer(modifier = Modifier.height(8.dp))
                                    DeliveryStatusStepper(currentStatusStr = order.status)
                                }
                            }
                            Spacer(modifier = Modifier.height(24.dp))
                        }
                        
                        // Map View Section (Stub for Maps Compose)
                        if (order.status == "out_for_delivery" || order.status == "delivered") {
                            item {
                                Card(
                                    modifier = Modifier.fillMaxWidth().height(250.dp),
                                    colors = CardDefaults.cardColors(containerColor = Color(0xFFE0E0E0)),
                                    shape = RoundedCornerShape(12.dp)
                                ) {
                                    Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                                        Text("Google Map View", color = Color.Gray, fontWeight = FontWeight.Bold)
                                        // In real implementation:
                                        // GoogleMap(...) {
                                        //     Marker(state = MarkerState(position = customerLatLng), icon = homeIcon)
                                        //     Polyline(points = routePoints)
                                        //     Marker(state = MarkerState(position = truckLatLng), icon = truckIcon)
                                        // }
                                    }
                                }
                                Spacer(modifier = Modifier.height(120.dp)) // space for absolute positioned card
                            }
                        }
                    }
                    
                    // Animated Delivery Partner Card
                    AnimatedVisibility(
                        visible = order.deliveryAssignment != null && (order.status == "out_for_delivery" || order.status == "delivered"),
                        enter = slideInVertically(initialOffsetY = { it }, animationSpec = tween(600)),
                        modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 32.dp, start = 16.dp, end = 16.dp)
                    ) {
                        order.deliveryAssignment?.let { assignment ->
                            Card(
                                modifier = Modifier.fillMaxWidth(),
                                colors = CardDefaults.cardColors(containerColor = Color(0xFFF3F4F6)),
                                shape = RoundedCornerShape(16.dp),
                                elevation = CardDefaults.cardElevation(8.dp)
                            ) {
                                Row(
                                    modifier = Modifier.padding(16.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    // CircularAvatar with initials
                                    Box(
                                        modifier = Modifier.size(56.dp).background(Color(0xFF4CAF50), CircleShape),
                                        contentAlignment = Alignment.Center
                                    ) {
                                        val initials = assignment.partnerName?.split(" ")?.mapNotNull { it.firstOrNull() }?.joinToString("")?.take(2) ?: "DP"
                                        Text(initials, color = Color.White, fontWeight = FontWeight.Bold, fontSize = 20.sp)
                                    }
                                    Spacer(modifier = Modifier.width(16.dp))
                                    Column(modifier = Modifier.weight(1f)) {
                                        Text(assignment.partnerName ?: "Delivery Partner", fontWeight = FontWeight.Bold, fontSize = 16.sp)
                                        Text(assignment.vehicleNumber ?: "Vehicle Info Not Available", color = Color.Gray, fontSize = 14.sp)
                                    }
                                    assignment.partnerPhone?.let { phone ->
                                        IconButton(
                                            onClick = { 
                                                val intent = Intent(Intent.ACTION_DIAL, Uri.parse("tel:$phone"))
                                                context.startActivity(intent)
                                            },
                                            modifier = Modifier.size(48.dp).background(Color.White, CircleShape)
                                        ) {
                                            Icon(Icons.Default.Phone, contentDescription = "Call", tint = Color(0xFF4CAF50))
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            is UiState.Error -> {
                Text((orderState as UiState.Error).message, color = Color.Red, modifier = Modifier.padding(padding))
            }
            else -> {}
        }
    }
}
