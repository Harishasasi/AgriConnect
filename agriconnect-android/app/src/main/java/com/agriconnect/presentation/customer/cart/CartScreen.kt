package com.agriconnect.presentation.customer.cart

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.ShoppingCart
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavController
import com.agriconnect.presentation.navigation.Screen
import com.agriconnect.data.remote.dto.CartItemDto
import com.agriconnect.presentation.farmer.dashboard.UiState

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CartScreen(
    navController: NavController,
    viewModel: CartViewModel = hiltViewModel()
) {
    val cartState by viewModel.cartState.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("My Cart", fontWeight = FontWeight.Bold, color = Color.White) },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = Color(0xFF0D1B0D))
            )
        },
        bottomBar = {
            if (cartState is UiState.Success) {
                val data = (cartState as UiState.Success).data
                if (data.items.isNotEmpty()) {
                    Surface(
                        shadowElevation = 16.dp,
                        color = Color(0xFF1E2E1E),
                        shape = RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp)
                    ) {
                        Column(modifier = Modifier.padding(24.dp)) {
                            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                Text("Subtotal", color = Color(0xFF9E9E9E))
                                Text("₹${data.subtotal}", fontWeight = FontWeight.SemiBold, color = Color.White)
                            }
                            Spacer(modifier = Modifier.height(8.dp))
                            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                Text("Delivery & GST", color = Color(0xFF9E9E9E))
                                Text("₹${data.deliveryCharge + data.gstAmount}", fontWeight = FontWeight.SemiBold, color = Color.White)
                            }
                            Divider(modifier = Modifier.padding(vertical = 12.dp), color = Color(0xFF3A4A3A))
                            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                Text("Total", fontSize = 20.sp, fontWeight = FontWeight.Bold, color = Color.White)
                                Text("₹${data.total}", fontSize = 20.sp, fontWeight = FontWeight.Bold, color = Color(0xFF4CAF50))
                            }
                            Spacer(modifier = Modifier.height(16.dp))
                            Button(
                                onClick = { navController.navigate(Screen.Checkout.route) },
                                modifier = Modifier.fillMaxWidth().height(50.dp),
                                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2E7D32)),
                                shape = RoundedCornerShape(12.dp)
                            ) {
                                Text("Proceed to Checkout", fontSize = 16.sp, fontWeight = FontWeight.Bold, color = Color.White)
                            }
                        }
                    }
                }
            }
        }
    ) { padding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(Brush.verticalGradient(listOf(Color(0xFF0D1B0D), Color(0xFF1A2E1A))))
                .padding(padding)
        ) {
            when (cartState) {
                is UiState.Loading -> {
                    Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Color(0xFF4CAF50))
                    }
                }
                is UiState.Success -> {
                    val data = (cartState as UiState.Success).data
                    if (data.items.isEmpty()) {
                        Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                Icon(Icons.Default.ShoppingCart, contentDescription = null, tint = Color(0xFF2E7D32).copy(alpha = 0.5f), modifier = Modifier.size(80.dp))
                                Spacer(modifier = Modifier.height(16.dp))
                                Text("Your cart is empty", color = Color(0xFF9E9E9E), fontSize = 18.sp, fontWeight = FontWeight.SemiBold)
                            }
                        }
                    } else {
                        LazyColumn(
                            modifier = Modifier.fillMaxSize().padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(16.dp)
                        ) {
                            items(data.items, key = { it.id }) { item ->
                                CartItemRow(item, viewModel)
                            }
                        }
                    }
                }
                is UiState.Error -> {
                    Text((cartState as UiState.Error).message, color = Color(0xFFFF6B6B), modifier = Modifier.padding(16.dp))
                }
                else -> {}
            }
        }
    }
}

@Composable
fun CartItemRow(item: CartItemDto, viewModel: CartViewModel) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = Color(0xFF1E2E1E)),
        elevation = CardDefaults.cardElevation(2.dp),
        shape = RoundedCornerShape(12.dp)
    ) {
        Row(modifier = Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(modifier = Modifier.size(80.dp).background(Color(0xFF2C3E2C), RoundedCornerShape(8.dp)))
            Spacer(modifier = Modifier.width(16.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(item.productName, fontWeight = FontWeight.Bold, fontSize = 16.sp, color = Color.White)
                Text("₹${item.pricePerUnit} / ${item.unit}", color = Color(0xFF4CAF50), fontWeight = FontWeight.SemiBold)
                Spacer(modifier = Modifier.height(8.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    IconButton(onClick = { viewModel.updateQty(item.id, item.quantity - 1) }, modifier = Modifier.size(28.dp).background(Color(0xFF3A4A3A), CircleShape)) { Text("-", color = Color.White, fontWeight = FontWeight.Bold) }
                    Text(item.quantity.toString(), modifier = Modifier.padding(horizontal = 16.dp), color = Color.White, fontWeight = FontWeight.Bold)
                    IconButton(onClick = { viewModel.updateQty(item.id, item.quantity + 1) }, modifier = Modifier.size(28.dp).background(Color(0xFF2E7D32), CircleShape)) { Text("+", color = Color.White, fontWeight = FontWeight.Bold) }
                }
            }
            IconButton(onClick = { viewModel.removeItem(item.id) }) {
                Icon(Icons.Default.Delete, contentDescription = "Delete", tint = Color(0xFFFF6B6B))
            }
        }
    }
}
