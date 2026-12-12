package com.agriconnect.presentation.farmer.orders

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.agriconnect.data.remote.dto.FarmerOrderDto
import com.agriconnect.presentation.farmer.dashboard.UiState

@Composable
fun FarmerOrdersScreen(
    navController: androidx.navigation.NavController,
    viewModel: FarmerOrdersViewModel = hiltViewModel()
) {
    val ordersState by viewModel.ordersState.collectAsState()
    var selectedFilter by remember { mutableStateOf("all") }

    LaunchedEffect(Unit) { viewModel.fetchOrders(selectedFilter) }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Brush.verticalGradient(listOf(Color(0xFF0D1B0D), Color(0xFF1A2E1A))))
    ) {
        Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
            Spacer(modifier = Modifier.height(8.dp))
            Text(
                "Order Management",
                style = MaterialTheme.typography.headlineMedium.copy(fontWeight = FontWeight.Bold),
                color = Color.White
            )
            Spacer(modifier = Modifier.height(16.dp))

            // Filter chips
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf("all" to "All", "placed" to "New", "preparing" to "Preparing", "packed" to "Packed").forEach { (key, label) ->
                    FilterChip(
                        selected = selectedFilter == key,
                        onClick = {
                            selectedFilter = key
                            viewModel.fetchOrders(key)
                        },
                        label = { Text(label, fontWeight = if (selectedFilter == key) FontWeight.Bold else FontWeight.Normal) },
                        colors = FilterChipDefaults.filterChipColors(
                            selectedContainerColor = Color(0xFF2E7D32),
                            selectedLabelColor = Color.White,
                            containerColor = Color(0xFF1E2E1E),
                            labelColor = Color(0xFF9E9E9E)
                        ),
                        border = FilterChipDefaults.filterChipBorder(
                            enabled = true,
                            selected = selectedFilter == key,
                            selectedBorderColor = Color.Transparent,
                            borderColor = Color(0xFF3A4A3A)
                        )
                    )
                }
            }

            Spacer(modifier = Modifier.height(16.dp))

            when (val state = ordersState) {
                is UiState.Loading -> {
                    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Color(0xFF4CAF50))
                    }
                }
                is UiState.Success -> {
                    val orders = state.data
                    if (orders.isEmpty()) {
                        Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                Text("📦", fontSize = 48.sp)
                                Spacer(modifier = Modifier.height(12.dp))
                                Text("No orders yet", color = Color.White, fontWeight = FontWeight.Bold)
                                Text("Orders will appear here", color = Color(0xFF9E9E9E))
                            }
                        }
                    } else {
                        LazyColumn(
                            verticalArrangement = Arrangement.spacedBy(12.dp),
                            contentPadding = PaddingValues(bottom = 80.dp)
                        ) {
                            items(orders) { order ->
                                FarmerOrderCard(order = order, onUpdateStatus = { newStatus ->
                                    viewModel.updateOrderStatus(order.order_item_id, newStatus)
                                })
                            }
                        }
                    }
                }
                is UiState.Error -> {
                    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            Text("⚠️ ${state.message}", color = Color(0xFFFF6B6B))
                            Spacer(modifier = Modifier.height(12.dp))
                            Button(
                                onClick = { viewModel.fetchOrders(selectedFilter) },
                                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2E7D32))
                            ) { Text("Retry") }
                        }
                    }
                }
                else -> {}
            }
        }
    }
}

@Composable
private fun FarmerOrderCard(order: FarmerOrderDto, onUpdateStatus: (String) -> Unit) {
    val statusColor = when (order.status) {
        "placed" -> Color(0xFFFF9800)
        "preparing" -> Color(0xFF2196F3)
        "packed" -> Color(0xFF4CAF50)
        "delivered" -> Color(0xFF8BC34A)
        else -> Color(0xFF9E9E9E)
    }

    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = Color(0xFF1E2E1E)),
        shape = RoundedCornerShape(16.dp),
        elevation = CardDefaults.cardElevation(4.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Text(
                    "Order #${order.order_id.take(8).uppercase()}",
                    fontWeight = FontWeight.Bold,
                    color = Color.White
                )
                Text(order.date.take(10), color = Color(0xFF9E9E9E), fontSize = 12.sp)
            }
            Spacer(modifier = Modifier.height(8.dp))
            Text(order.product_name, color = Color(0xFF9E9E9E))
            Text(
                "${order.quantity} ${order.unit} — ₹${order.subtotal}",
                color = Color(0xFF4CAF50),
                fontWeight = FontWeight.SemiBold
            )
            Spacer(modifier = Modifier.height(12.dp))
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Surface(
                    color = statusColor.copy(alpha = 0.15f),
                    shape = RoundedCornerShape(20.dp),
                    tonalElevation = 0.dp
                ) {
                    Text(
                        order.status.uppercase(),
                        color = statusColor,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 4.dp)
                    )
                }
                if (order.status in listOf("placed", "preparing")) {
                    val next = if (order.status == "placed") "preparing" else "packed"
                    OutlinedButton(
                        onClick = { onUpdateStatus(next) },
                        shape = RoundedCornerShape(12.dp),
                        contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp),
                        colors = ButtonDefaults.outlinedButtonColors(contentColor = Color(0xFF4CAF50)),
                        border = ButtonDefaults.outlinedButtonBorder.copy(width = 1.dp)
                    ) {
                        Text("→ ${next.replaceFirstChar { it.uppercase() }}", fontSize = 12.sp)
                    }
                }
            }
        }
    }
}
