package com.orderflow;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.List;

/**
 * Generates sample raw order JSON batches for the OrderFlow-DE pipeline.
 * Includes valid records as well as intentional bad records (nulls, negative prices, duplicates)
 * to exercise downstream Python Data Validation and Quarantine logic.
 */
public class OrderBatchProducer {

    public static void main(String[] args) throws IOException {
        String outputDir = args.length > 0 ? args[0] : "../data/raw";
        Files.createDirectories(Path.of(outputDir));

        String dateTag = LocalDate.now().format(DateTimeFormatter.ofPattern("yyyy_MM_dd"));
        Path outFile = Path.of(outputDir, "orders_batch_" + dateTag + ".json");

        List<String> records = List.of(
            "{\"order_id\": \"ORD-1001\", \"customer_id\": \"CUST-01\", \"customer_name\": \"Aarav Sharma\", \"customer_city\": \"Bengaluru\", \"product_id\": \"PROD-10\", \"product_name\": \"Mechanical Keyboard\", \"category\": \"Electronics\", \"quantity\": 2, \"unit_price\": 3500.00, \"order_timestamp\": \"2026-12-12T10:15:00\"}",
            "{\"order_id\": \"ORD-1002\", \"customer_id\": \"CUST-02\", \"customer_name\": \"Sneha Kulkarni\", \"customer_city\": \"Pune\", \"product_id\": \"PROD-11\", \"product_name\": \"USB-C Hub\", \"category\": \"Accessories\", \"quantity\": 1, \"unit_price\": 1800.00, \"order_timestamp\": \"2026-12-12T11:05:00\"}",
            "{\"order_id\": \"ORD-1003\", \"customer_id\": null, \"customer_name\": \"Invalid Null Customer\", \"customer_city\": \"Bengaluru\", \"product_id\": \"PROD-10\", \"product_name\": \"Mechanical Keyboard\", \"category\": \"Electronics\", \"quantity\": 1, \"unit_price\": 3500.00, \"order_timestamp\": \"2026-12-12T11:20:00\"}",
            "{\"order_id\": \"ORD-1004\", \"customer_id\": \"CUST-03\", \"customer_name\": \"Rohan Verma\", \"customer_city\": \"Remote\", \"product_id\": \"PROD-12\", \"product_name\": \"Laptop Stand\", \"category\": \"Accessories\", \"quantity\": 1, \"unit_price\": -450.00, \"order_timestamp\": \"2026-12-12T12:00:00\"}",
            "{\"order_id\": \"ORD-1001\", \"customer_id\": \"CUST-01\", \"customer_name\": \"Aarav Sharma\", \"customer_city\": \"Bengaluru\", \"product_id\": \"PROD-10\", \"product_name\": \"Mechanical Keyboard\", \"category\": \"Electronics\", \"quantity\": 2, \"unit_price\": 3500.00, \"order_timestamp\": \"2026-12-12T10:15:00\"}"
        );

        String jsonArray = "[\n  " + String.join(",\n  ", records) + "\n]\n";
        Files.writeString(outFile, jsonArray);
        System.out.println("Generated raw batch: " + outFile.toAbsolutePath());
    }
}
