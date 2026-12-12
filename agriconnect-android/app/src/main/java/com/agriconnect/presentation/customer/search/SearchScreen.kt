package com.agriconnect.presentation.customer.search

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Search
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
import androidx.navigation.NavController
import com.agriconnect.data.remote.dto.ProductDto
import com.agriconnect.presentation.farmer.dashboard.UiState
import com.agriconnect.presentation.navigation.Screen
import kotlinx.coroutines.delay

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SearchScreen(
    navController: NavController,
    viewModel: SearchViewModel = hiltViewModel()
) {
    var query by remember { mutableStateOf("") }
    val searchState by viewModel.searchState.collectAsState()
    val autocompleteState by viewModel.autocompleteState.collectAsState()

    // Debounced search: call API after user stops typing for 400ms
    LaunchedEffect(query) {
        if (query.length >= 2) {
            delay(400)
            viewModel.search(query)
        } else if (query.isEmpty()) {
            viewModel.clearSearch()
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = { navController.popBackStack() }) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Back", tint = Color.White)
                    }
                },
                title = {
                    OutlinedTextField(
                        value = query,
                        onValueChange = { query = it },
                        placeholder = { Text("Search fresh produce...", color = Color(0xFF9E9E9E)) },
                        leadingIcon = {
                            Icon(Icons.Default.Search, contentDescription = null, tint = Color(0xFF4CAF50))
                        },
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(end = 8.dp),
                        singleLine = true,
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedBorderColor = Color(0xFF4CAF50),
                            unfocusedBorderColor = Color(0xFF3A4A3A),
                            focusedTextColor = Color.White,
                            unfocusedTextColor = Color.White,
                            focusedContainerColor = Color(0xFF1E2E1E),
                            unfocusedContainerColor = Color(0xFF1E2E1E),
                            cursorColor = Color(0xFF4CAF50)
                        ),
                        shape = RoundedCornerShape(12.dp)
                    )
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = Color(0xFF0D1B0D))
            )
        }
    ) { padding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(Brush.verticalGradient(listOf(Color(0xFF0D1B0D), Color(0xFF1A2E1A))))
                .padding(padding)
        ) {
            when {
                // Show autocomplete suggestions
                query.length in 1..2 -> {
                    Column(modifier = Modifier.padding(16.dp)) {
                        Text(
                            "Type at least 2 characters to search",
                            color = Color(0xFF9E9E9E),
                            fontSize = 14.sp
                        )
                    }
                }

                query.isEmpty() -> {
                    // Empty state - show popular searches
                    Column(
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(24.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Text("🔍", fontSize = 64.sp)
                        Spacer(modifier = Modifier.height(16.dp))
                        Text(
                            "Search for fresh produce",
                            color = Color.White,
                            fontSize = 20.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                        Text(
                            "Find tomatoes, ragi, mangoes and more",
                            color = Color(0xFF9E9E9E),
                            fontSize = 14.sp
                        )
                        Spacer(modifier = Modifier.height(32.dp))
                        Text("Popular Searches", color = Color(0xFF4CAF50), fontWeight = FontWeight.Bold)
                        Spacer(modifier = Modifier.height(12.dp))
                        listOf("Tomatoes", "Onions", "Mangoes", "Ragi", "Spinach").forEach { term ->
                            Surface(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(vertical = 4.dp)
                                    .clickable { query = term },
                                color = Color(0xFF1E2E1E),
                                shape = RoundedCornerShape(10.dp)
                            ) {
                                Row(
                                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 12.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        Icons.Default.Search,
                                        contentDescription = null,
                                        tint = Color(0xFF4CAF50),
                                        modifier = Modifier.size(16.dp)
                                    )
                                    Spacer(modifier = Modifier.width(12.dp))
                                    Text(term, color = Color.White)
                                }
                            }
                        }
                    }
                }

                else -> {
                    // Show search results
                    Column {
                        when (val state = searchState) {
                            is UiState.Loading -> {
                                Box(
                                    modifier = Modifier.fillMaxSize(),
                                    contentAlignment = Alignment.Center
                                ) {
                                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                        CircularProgressIndicator(color = Color(0xFF4CAF50))
                                        Spacer(modifier = Modifier.height(8.dp))
                                        Text(
                                            "Searching for '$query'...",
                                            color = Color(0xFF9E9E9E),
                                            fontSize = 14.sp
                                        )
                                    }
                                }
                            }

                            is UiState.Success -> {
                                val products = state.data
                                if (products.isEmpty()) {
                                    Box(
                                        modifier = Modifier.fillMaxSize(),
                                        contentAlignment = Alignment.Center
                                    ) {
                                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                            Text("🌾", fontSize = 48.sp)
                                            Spacer(modifier = Modifier.height(12.dp))
                                            Text(
                                                "No results for '$query'",
                                                color = Color.White,
                                                fontWeight = FontWeight.SemiBold
                                            )
                                            Text(
                                                "Try a different search term",
                                                color = Color(0xFF9E9E9E),
                                                fontSize = 13.sp
                                            )
                                        }
                                    }
                                } else {
                                    Text(
                                        text = "${products.size} results for '$query'",
                                        color = Color(0xFF9E9E9E),
                                        fontSize = 13.sp,
                                        modifier = Modifier.padding(horizontal = 16.dp, vertical = 12.dp)
                                    )
                                    LazyColumn(
                                        modifier = Modifier.fillMaxSize(),
                                        verticalArrangement = Arrangement.spacedBy(10.dp),
                                        contentPadding = PaddingValues(horizontal = 16.dp, vertical = 4.dp)
                                    ) {
                                        items(products) { product ->
                                            SearchResultCard(
                                                product = product,
                                                onClick = {
                                                    navController.navigate(
                                                        Screen.ProductDetail.createRoute(product.id)
                                                    )
                                                }
                                            )
                                        }
                                        item { Spacer(modifier = Modifier.height(80.dp)) }
                                    }
                                }
                            }

                            is UiState.Error -> {
                                Box(
                                    modifier = Modifier.fillMaxSize(),
                                    contentAlignment = Alignment.Center
                                ) {
                                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                        Text("⚠️", fontSize = 48.sp)
                                        Spacer(modifier = Modifier.height(8.dp))
                                        Text(state.message, color = Color(0xFFFF6B6B))
                                        Spacer(modifier = Modifier.height(16.dp))
                                        Button(
                                            onClick = { viewModel.search(query) },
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
        }
    }
}

@Composable
private fun SearchResultCard(product: ProductDto, onClick: () -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth().clickable(onClick = onClick),
        colors = CardDefaults.cardColors(containerColor = Color(0xFF1E2E1E)),
        shape = RoundedCornerShape(14.dp)
    ) {
        Row(modifier = Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            // Image placeholder
            Box(
                modifier = Modifier
                    .size(72.dp)
                    .background(Color(0xFF2C3E2C), RoundedCornerShape(10.dp)),
                contentAlignment = Alignment.Center
            ) {
                Text("🌿", fontSize = 28.sp)
            }
            Spacer(modifier = Modifier.width(14.dp))
            Column(modifier = Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(product.name, fontWeight = FontWeight.Bold, color = Color.White, fontSize = 16.sp)
                    if (product.isOrganic) {
                        Spacer(modifier = Modifier.width(6.dp))
                        Surface(
                            color = Color(0xFF4CAF50),
                            shape = RoundedCornerShape(4.dp)
                        ) {
                            Text(
                                "Organic",
                                color = Color.White,
                                fontSize = 9.sp,
                                modifier = Modifier.padding(horizontal = 5.dp, vertical = 2.dp)
                            )
                        }
                    }
                }
                Spacer(modifier = Modifier.height(3.dp))
                Text(
                    product.farmer?.name ?: "",
                    color = Color(0xFF9E9E9E),
                    fontSize = 12.sp
                )
                if (!product.farmer?.village.isNullOrEmpty()) {
                    Text(
                        "${product.farmer?.village}, ${product.farmer?.district}",
                        color = Color(0xFF6E6E6E),
                        fontSize = 11.sp
                    )
                }
                Spacer(modifier = Modifier.height(6.dp))
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        "₹${product.pricePerUnit}/${product.unit}",
                        color = Color(0xFF4CAF50),
                        fontWeight = FontWeight.Bold,
                        fontSize = 15.sp
                    )
                    if (product.distanceKm != null && product.distanceKm > 0) {
                        Text(
                            "${product.distanceKm.toInt()} km away",
                            color = Color(0xFF9E9E9E),
                            fontSize = 11.sp
                        )
                    }
                }
            }
        }
    }
}
