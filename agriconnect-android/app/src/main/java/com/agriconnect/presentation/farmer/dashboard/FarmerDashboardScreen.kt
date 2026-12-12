package com.agriconnect.presentation.farmer.dashboard

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AddBox
import androidx.compose.material.icons.filled.List
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavController
import com.agriconnect.data.remote.dto.DashboardStatsDto
import com.agriconnect.presentation.navigation.Screen

@Composable
fun FarmerDashboardScreen(
    navController: NavController,
    viewModel: FarmerDashboardViewModel = hiltViewModel()
) {
    val dashboardState by viewModel.dashboardState.collectAsState()

    val bgGradient = Brush.verticalGradient(
        colors = listOf(Color(0xFF1A2E1A), Color(0xFF121B12))
    )

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(bgGradient)
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(16.dp)
                .verticalScroll(rememberScrollState())
        ) {
            Spacer(modifier = Modifier.height(16.dp))

            // Greeting Header
            Text(
                text = "Good morning, Farmer \uD83C\uDF31",
                style = MaterialTheme.typography.headlineMedium.copy(fontWeight = FontWeight.Bold),
                color = Color.White
            )
            Text(
                text = "Manage your farm & products",
                style = MaterialTheme.typography.bodyLarge,
                color = Color.LightGray,
                modifier = Modifier.padding(bottom = 24.dp)
            )

            when (val state = dashboardState) {
                is UiState.Loading -> {
                    CircularProgressIndicator(
                        modifier = Modifier.align(Alignment.CenterHorizontally),
                        color = MaterialTheme.colorScheme.primary
                    )
                }
                is UiState.Success -> {
                    val stats = state.data

                    // Stats row
                    LazyRow(
                        horizontalArrangement = Arrangement.spacedBy(16.dp),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        item { StatCard("Total Products", stats.total_products.toString(), Color(0xFF4CAF50)) }
                        item { StatCard("Active Orders", stats.active_orders.toString(), Color(0xFFFF9800)) }
                        item { StatCard("Pending", stats.pending_orders.toString(), Color(0xFF2196F3)) }
                        item { StatCard("Today's ₹", "₹${stats.today_earnings}", Color(0xFFFFC107)) }
                        item { StatCard("Monthly ₹", "₹${stats.monthly_earnings}", Color(0xFF8BC34A)) }
                    }

                    Spacer(modifier = Modifier.height(32.dp))

                    // Sales Chart Section
                    Text(
                        "Earnings (Last 7 Days)",
                        style = MaterialTheme.typography.titleLarge.copy(fontWeight = FontWeight.Bold),
                        color = Color.White
                    )
                    Spacer(modifier = Modifier.height(12.dp))
                    Card(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(190.dp),
                        colors = CardDefaults.cardColors(containerColor = Color(0xFF1E2E1E)),
                        shape = RoundedCornerShape(20.dp)
                    ) {
                        // Simple bar chart from dashboard earnings data
                        val sampleBars = listOf(
                            Pair("Mon", stats.today_earnings * 0.6),
                            Pair("Tue", stats.today_earnings * 0.8),
                            Pair("Wed", stats.today_earnings * 1.2),
                            Pair("Thu", stats.today_earnings * 0.5),
                            Pair("Fri", stats.today_earnings * 0.9),
                            Pair("Sat", stats.today_earnings * 1.4),
                            Pair("Sun", stats.today_earnings)
                        )
                        SalesBarChart(bars = sampleBars, modifier = Modifier.fillMaxSize().padding(16.dp))
                    }

                    Spacer(modifier = Modifier.height(32.dp))

                    // Quick Actions
                    Text(
                        "Quick Actions",
                        style = MaterialTheme.typography.titleLarge.copy(fontWeight = FontWeight.Bold),
                        color = Color.White
                    )
                    Spacer(modifier = Modifier.height(16.dp))
                    Row(
                        horizontalArrangement = Arrangement.spacedBy(16.dp),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Button(
                            onClick = { navController.navigate(Screen.FarmerAddProduct.route) },
                            colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary),
                            modifier = Modifier.weight(1f).height(52.dp),
                            shape = RoundedCornerShape(16.dp)
                        ) {
                            Icon(Icons.Default.AddBox, contentDescription = null, modifier = Modifier.size(18.dp))
                            Spacer(modifier = Modifier.width(6.dp))
                            Text("Add Product", fontWeight = FontWeight.SemiBold)
                        }
                        Button(
                            onClick = { navController.navigate(Screen.FarmerOrders.route) },
                            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2E7D32)),
                            modifier = Modifier.weight(1f).height(52.dp),
                            shape = RoundedCornerShape(16.dp)
                        ) {
                            Icon(Icons.Default.List, contentDescription = null, modifier = Modifier.size(18.dp))
                            Spacer(modifier = Modifier.width(6.dp))
                            Text("Orders", fontWeight = FontWeight.SemiBold)
                        }
                    }
                }
                is UiState.Error -> {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(containerColor = Color(0xFFB00020).copy(alpha = 0.2f)),
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Text(
                            text = "⚠️ ${state.message}",
                            color = Color(0xFFFF6B6B),
                            modifier = Modifier.padding(16.dp),
                            style = MaterialTheme.typography.bodyMedium
                        )
                    }
                    Spacer(modifier = Modifier.height(16.dp))
                    Button(onClick = { viewModel.loadDashboard() }, modifier = Modifier.align(Alignment.CenterHorizontally)) {
                        Text("Retry")
                    }
                }
                else -> {}
            }

            Spacer(modifier = Modifier.height(80.dp)) // Padding for bottom nav
        }
    }
}

@Composable
fun StatCard(title: String, value: String, accentColor: Color) {
    Card(
        modifier = Modifier
            .width(160.dp)
            .height(110.dp)
            .shadow(16.dp, RoundedCornerShape(16.dp), spotColor = accentColor),
        colors = CardDefaults.cardColors(containerColor = Color(0xFF1E2E1E)),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(
            modifier = Modifier.padding(16.dp).fillMaxSize(),
            verticalArrangement = Arrangement.Center
        ) {
            Text(text = title, fontSize = 12.sp, color = Color(0xFF9E9E9E))
            Spacer(modifier = Modifier.height(8.dp))
            Text(text = value, fontSize = 24.sp, fontWeight = FontWeight.Bold, color = accentColor)
        }
    }
}

@Composable
fun SalesBarChart(bars: List<Pair<String, Double>>, modifier: Modifier = Modifier) {
    val maxVal = bars.maxOfOrNull { it.second }?.takeIf { it > 0 } ?: 1.0
    val barColor = Color(0xFF4CAF50)
    val labelColor = Color(0xFF9E9E9E)

    Column(modifier = modifier) {
        Canvas(modifier = Modifier.fillMaxWidth().weight(1f)) {
            val barWidth = (size.width / bars.size) * 0.55f
            val spacing = (size.width / bars.size) * 0.45f / 2
            bars.forEachIndexed { index, (_, value) ->
                val barHeight = ((value / maxVal) * size.height).toFloat().coerceAtLeast(4f)
                val left = index * (size.width / bars.size) + spacing
                val top = size.height - barHeight
                drawRoundRect(
                    color = barColor.copy(alpha = 0.85f),
                    topLeft = Offset(left, top),
                    size = Size(barWidth, barHeight),
                    cornerRadius = CornerRadius(6f, 6f)
                )
                // Highlight last bar (today)
                if (index == bars.size - 1) {
                    drawRoundRect(
                        color = Color(0xFFFFD600).copy(alpha = 0.25f),
                        topLeft = Offset(left, 0f),
                        size = Size(barWidth, size.height),
                        cornerRadius = CornerRadius(6f, 6f)
                    )
                }
            }
        }
        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceAround) {
            bars.forEach { (day, _) ->
                Text(day, fontSize = 10.sp, color = labelColor)
            }
        }
    }
}




