package com.agriconnect.presentation.customer.order

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavController
import com.agriconnect.presentation.navigation.Screen
import com.agriconnect.data.remote.dto.OrderDto
import com.agriconnect.presentation.farmer.dashboard.UiState

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun OrderHistoryScreen(
    navController: NavController,
    viewModel: OrderHistoryViewModel = hiltViewModel()
) {
    val historyState by viewModel.historyState.collectAsState()

    Scaffold(
        topBar = { TopAppBar(title = { Text("Order History") }) }
    ) { padding ->
        when (historyState) {
            is UiState.Loading -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = Color(0xFF4CAF50))
                }
            }
            is UiState.Success -> {
                val orders = (historyState as UiState.Success).data
                if (orders.isEmpty()) {
                    Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        Text("No orders yet.", color = Color.Gray)
                    }
                } else {
                    LazyColumn(
                        modifier = Modifier.fillMaxSize().padding(padding).padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(16.dp)
                    ) {
                        items(orders, key = { it.id }) { order ->
                            OrderHistoryCard(order, navController)
                        }
                    }
                }
            }
            is UiState.Error -> {
                Text((historyState as UiState.Error).message, color = Color.Red, modifier = Modifier.padding(padding))
            }
            else -> {}
        }
    }
}

@Composable
fun OrderHistoryCard(order: OrderDto, navController: NavController) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(2.dp),
        shape = RoundedCornerShape(12.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text("Order ID: ${order.id.take(8).uppercase()}", fontWeight = FontWeight.Bold)
                Surface(
                    color = if (order.status == "delivered") Color(0xFFE8F5E9) else Color(0xFFFFF3E0),
                    shape = RoundedCornerShape(12.dp)
                ) {
                    Text(
                        order.status.uppercase(),
                        color = if (order.status == "delivered") Color(0xFF2E7D32) else Color(0xFFEF6C00),
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp)
                    )
                }
            }
            Spacer(modifier = Modifier.height(8.dp))
            Text("Date: ${order.createdAt.take(10)}", color = Color.Gray, fontSize = 12.sp)
            Spacer(modifier = Modifier.height(16.dp))
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Text("₹${order.finalAmount}", fontWeight = FontWeight.Bold, fontSize = 18.sp, color = Color(0xFF4CAF50))
                OutlinedButton(
                    onClick = { navController.navigate(Screen.OrderTracking.createRoute(order.id)) },
                    shape = RoundedCornerShape(8.dp)
                ) {
                    Text("Track", color = Color(0xFF4CAF50))
                }
            }
        }
    }
}
