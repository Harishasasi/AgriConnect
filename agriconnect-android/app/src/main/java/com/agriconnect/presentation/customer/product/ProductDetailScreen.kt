package com.agriconnect.presentation.customer.product

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavController
import com.agriconnect.presentation.farmer.dashboard.UiState

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProductDetailScreen(
    productId: String,
    navController: NavController,
    viewModel: ProductDetailViewModel = hiltViewModel()
) {
    val productState by viewModel.productState.collectAsState()

    // Dream UI: Dark & Futuristic
    val backgroundColor = Color(0xFF121212)
    val neonGreen = Color(0xFF00FF7F)
    val glowingGold = Color(0xFFFFD700)

    Scaffold(
        containerColor = backgroundColor,
        topBar = {
            TopAppBar(
                title = { },
                navigationIcon = {
                    IconButton(onClick = { navController.popBackStack() }) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Back", tint = Color.White)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = Color.Transparent)
            )
        },
        bottomBar = {
            if (productState is UiState.Success) {
                val product = (productState as UiState.Success).data
                val context = androidx.compose.ui.platform.LocalContext.current
                val quantity by viewModel.quantity.collectAsState()

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(Color(0xFF1E1E1E))
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Text("Quantity (${product.unit}):", color = Color.White, fontWeight = FontWeight.SemiBold)
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            IconButton(onClick = { viewModel.decrementQuantity() }) {
                                Text("-", color = Color.White, fontSize = 24.sp, fontWeight = FontWeight.Bold)
                            }
                            Text(String.format("%.1f", quantity), color = Color.White, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 16.dp))
                            IconButton(onClick = { viewModel.incrementQuantity(product.stockAvailable) }) {
                                Text("+", color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                    }

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(16.dp)
                    ) {
                        Button(
                            onClick = { 
                                viewModel.addToCart(
                                    onSuccess = { android.widget.Toast.makeText(context, "Added to cart!", android.widget.Toast.LENGTH_SHORT).show() },
                                    onError = { msg -> android.widget.Toast.makeText(context, msg, android.widget.Toast.LENGTH_SHORT).show() }
                                )
                            },
                            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2C2C2C)),
                            shape = RoundedCornerShape(12.dp),
                            modifier = Modifier.weight(1f).height(56.dp)
                        ) {
                            Text("Add to Cart", color = Color.White)
                        }
                        Button(
                            onClick = { 
                                viewModel.addToCart(
                                    onSuccess = { navController.navigate(com.agriconnect.presentation.navigation.Screen.Cart.route) },
                                    onError = { msg -> android.widget.Toast.makeText(context, msg, android.widget.Toast.LENGTH_SHORT).show() }
                                )
                            },
                            colors = ButtonDefaults.buttonColors(containerColor = neonGreen),
                            shape = RoundedCornerShape(12.dp),
                            modifier = Modifier.weight(1f).height(56.dp)
                                .shadow(16.dp, RoundedCornerShape(12.dp), spotColor = neonGreen)
                        ) {
                            Text("Buy Now", color = Color.Black, fontWeight = FontWeight.Bold)
                        }
                    }
                }
            }
        }
    ) { padding ->
        when (productState) {
            is UiState.Loading -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = neonGreen)
                }
            }
            is UiState.Success -> {
                val product = (productState as UiState.Success).data
                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                ) {
                    // Parallax Image Placeholder
                    item {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(350.dp)
                                .background(Color(0xFF2A3B2C))
                        ) {
                            if (product.isOrganic) {
                                Surface(
                                    color = Color(0x8000FF7F),
                                    shape = RoundedCornerShape(8.dp),
                                    modifier = Modifier
                                        .align(Alignment.BottomStart)
                                        .padding(16.dp)
                                ) {
                                    Text("100% ORGANIC", color = Color.White, fontWeight = FontWeight.Bold, modifier = Modifier.padding(8.dp))
                                }
                            }
                        }
                    }

                    item {
                        Column(modifier = Modifier.padding(24.dp)) {
                            // Title & Price
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(
                                    product.name,
                                    fontSize = 28.sp,
                                    fontWeight = FontWeight.ExtraBold,
                                    color = Color.White
                                )
                                Text(
                                    "₹${product.pricePerUnit} / ${product.unit}",
                                    fontSize = 22.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = glowingGold
                                )
                            }
                            
                            Spacer(modifier = Modifier.height(24.dp))

                            // Farmer Glassmorphism Card
                            Card(
                                modifier = Modifier.fillMaxWidth(),
                                colors = CardDefaults.cardColors(containerColor = Color(0xFF1E1E1E).copy(alpha = 0.8f)),
                                shape = RoundedCornerShape(16.dp)
                            ) {
                                Row(
                                    modifier = Modifier.padding(16.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Box(
                                        modifier = Modifier
                                            .size(50.dp)
                                            .clip(CircleShape)
                                            .background(Color.DarkGray)
                                    )
                                    Spacer(modifier = Modifier.width(16.dp))
                                    Column {
                                        Text(product.farmer?.name ?: "Unknown Farmer", color = Color.White, fontWeight = FontWeight.Bold)
                                        Text("${product.farmer?.village}, ${product.farmer?.district}", color = Color.Gray, fontSize = 12.sp)
                                    }
                                }
                            }

                            Spacer(modifier = Modifier.height(24.dp))

                            Text("Description", color = Color.White, fontSize = 18.sp, fontWeight = FontWeight.Bold)
                            Spacer(modifier = Modifier.height(8.dp))
                            Text(
                                product.description ?: "No description provided.",
                                color = Color.LightGray,
                                lineHeight = 24.sp
                            )
                        }
                    }
                }
            }
            is UiState.Error -> {
                Box(modifier = Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                    Text((productState as UiState.Error).message, color = Color.Red)
                }
            }
            else -> {}
        }
    }
}
