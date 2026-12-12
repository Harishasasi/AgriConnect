package com.agriconnect.presentation.farmer.reports

import android.app.DownloadManager
import android.content.Context
import android.net.Uri
import android.os.Environment
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Download
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.agriconnect.presentation.common.charts.BarChart
import com.agriconnect.presentation.common.charts.LineChart

// Stub UI Models
data class ProductBreakdownUiModel(
    val name: String,
    val revenue: Float,
    val orders: Int,
    val avgRating: Float
)

data class ReportsUiState(
    val totalRevenue: Float = 125000f,
    val totalOrders: Int = 145,
    val unitsSold: Float = 340f,
    val bestProduct: String = "Organic Tomatoes",
    val dailyRevenue: List<Pair<String, Float>> = listOf(
        "Mon" to 1200f, "Tue" to 2100f, "Wed" to 1500f, "Thu" to 3400f, "Fri" to 2200f, "Sat" to 4000f, "Sun" to 3100f
    ),
    val productBreakdown: List<ProductBreakdownUiModel> = listOf(
        ProductBreakdownUiModel("Tomatoes", 45000f, 45, 4.8f),
        ProductBreakdownUiModel("Potatoes", 30000f, 60, 4.5f),
        ProductBreakdownUiModel("Onions", 25000f, 30, 4.2f),
        ProductBreakdownUiModel("Carrots", 25000f, 10, 4.9f)
    )
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FarmerReportsScreen(navController: androidx.navigation.NavController) {
    val state by remember { mutableStateOf(ReportsUiState()) }
    var selectedPreset by remember { mutableStateOf("30 Days") }
    val presets = listOf("Today", "7 Days", "30 Days", "3 Months")
    val context = LocalContext.current

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Reports & Analytics") },
                actions = {
                    IconButton(onClick = { downloadCsv(context) }) {
                        Icon(Icons.Default.Download, contentDescription = "Export CSV", tint = Color(0xFF4CAF50))
                    }
                }
            )
        }
    ) { padding ->
        LazyColumn(modifier = Modifier.padding(padding).fillMaxSize()) {
            
            // 1. Date Range Presets
            item {
                LazyRow(modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp)) {
                    items(presets) { preset ->
                        FilterChip(
                            selected = selectedPreset == preset,
                            onClick = { selectedPreset = preset },
                            label = { Text(preset) },
                            modifier = Modifier.padding(end = 8.dp),
                            colors = FilterChipDefaults.filterChipColors(
                                selectedContainerColor = Color(0xFFE8F5E9),
                                selectedLabelColor = Color(0xFF2E7D32)
                            )
                        )
                    }
                }
            }
            
            // 2. KPI Cards
            item {
                Row(modifier = Modifier.padding(16.dp).fillMaxWidth()) {
                    KpiCard("Revenue", "₹${state.totalRevenue.toInt()}", Modifier.weight(1f))
                    Spacer(modifier = Modifier.width(8.dp))
                    KpiCard("Orders", "${state.totalOrders}", Modifier.weight(1f))
                }
                Row(modifier = Modifier.padding(horizontal = 16.dp).fillMaxWidth()) {
                    KpiCard("Units Sold", "${state.unitsSold.toInt()}", Modifier.weight(1f))
                    Spacer(modifier = Modifier.width(8.dp))
                    KpiCard("Top Item", state.bestProduct, Modifier.weight(1f))
                }
            }
            
            // 3. Line Chart (Revenue Trend)
            item {
                Card(
                    modifier = Modifier.fillMaxWidth().padding(16.dp),
                    colors = CardDefaults.cardColors(containerColor = Color.White),
                    elevation = CardDefaults.cardElevation(2.dp)
                ) {
                    Column(modifier = Modifier.padding(16.dp)) {
                        Text("Revenue Trend", fontWeight = FontWeight.Bold)
                        LineChart(
                            data = state.dailyRevenue,
                            modifier = Modifier.fillMaxWidth().height(200.dp)
                        )
                    }
                }
            }
            
            // 4. Bar Chart (Product Performance)
            item {
                Card(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                    colors = CardDefaults.cardColors(containerColor = Color.White),
                    elevation = CardDefaults.cardElevation(2.dp)
                ) {
                    Column(modifier = Modifier.padding(16.dp)) {
                        Text("Product Breakdown", fontWeight = FontWeight.Bold)
                        BarChart(
                            data = state.productBreakdown.map { it.name to it.revenue },
                            modifier = Modifier.fillMaxWidth()
                        )
                    }
                }
                Spacer(modifier = Modifier.height(16.dp))
            }
            
            // 5. Data Table
            item {
                Text("Detailed Metrics", fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp))
            }
            
            items(state.productBreakdown) { product ->
                Column(modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp)) {
                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text(product.name, fontWeight = FontWeight.Bold, fontSize = 16.sp)
                        Text("₹${product.revenue.toInt()}", color = Color(0xFF4CAF50), fontWeight = FontWeight.Bold)
                    }
                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text("${product.orders} orders", color = Color.Gray, fontSize = 14.sp)
                        Text("★ ${product.avgRating}", color = Color(0xFFFFC107), fontSize = 14.sp)
                    }
                    Divider(modifier = Modifier.padding(top = 8.dp))
                }
            }
        }
    }
}

@Composable
fun KpiCard(title: String, value: String, modifier: Modifier = Modifier) {
    Card(
        modifier = modifier,
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(1.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(title, color = Color.Gray, fontSize = 12.sp)
            Spacer(modifier = Modifier.height(4.dp))
            Text(value, fontWeight = FontWeight.Bold, fontSize = 18.sp, color = Color.Black)
        }
    }
}

private fun downloadCsv(context: Context) {
    val downloadManager = context.getSystemService(Context.DOWNLOAD_SERVICE) as DownloadManager
    val uri = Uri.parse("${com.agriconnect.BuildConfig.BASE_URL}reports/farmer/export-csv")
    
    val request = DownloadManager.Request(uri)
        .setTitle("Farmer Report")
        .setDescription("Downloading CSV report...")
        .setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED)
        .setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, "farmer_report.csv")
        .setAllowedOverMetered(true)
        .setAllowedOverRoaming(true)
        
    // Needs JWT in header for real implementation
    // request.addRequestHeader("Authorization", "Bearer $token")
        
    downloadManager.enqueue(request)
}
