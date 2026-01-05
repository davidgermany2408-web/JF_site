import 'package:flutter/material.dart';

class AdminDashboardScreen extends StatelessWidget {
  const AdminDashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Админ панель'),
      ),
      body: const Center(
        child: Text('Админ панель (используйте веб-интерфейс: http://localhost:8000/admin)'),
      ),
    );
  }
}




