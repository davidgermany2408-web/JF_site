import 'package:flutter/material.dart';
import '../services/project_service.dart';

class VolunteerProfileScreen extends StatefulWidget {
  final String volunteerId;
  final String volunteerName;

  const VolunteerProfileScreen({
    required this.volunteerId,
    required this.volunteerName,
    super.key,
  });

  @override
  State<VolunteerProfileScreen> createState() => _VolunteerProfileScreenState();
}

class _VolunteerProfileScreenState extends State<VolunteerProfileScreen> {
  final ProjectService _projectService = ProjectService();
  bool _isLoading = true;
  List<Map<String, dynamic>> _projects = [];
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadVolunteerProjects();
  }

  Future<void> _loadVolunteerProjects() async {
    try {
      final projects = await _projectService.getUserVolunteerProjects(widget.volunteerId);
      if (mounted) {
        setState(() {
          _projects = projects;
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _error = e.toString();
          _isLoading = false;
        });
        if (!context.mounted) return;
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Ошибка загрузки: $_error'), backgroundColor: Colors.red),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Профиль волонтера: ${widget.volunteerName}'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      const Icon(Icons.error_outline, size: 64, color: Colors.red),
                      const SizedBox(height: 16),
                      Text('Ошибка: $_error'),
                      const SizedBox(height: 24),
                      ElevatedButton(
                        onPressed: _loadVolunteerProjects,
                        child: const Text('Повторить'),
                      ),
                    ],
                  ),
                )
              : _projects.isEmpty
                  ? Center(
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          const Icon(Icons.volunteer_activism, size: 64, color: Colors.grey),
                          const SizedBox(height: 16),
                          const Text(
                            'Проекты не найдены',
                            style: TextStyle(fontSize: 18, color: Colors.grey),
                          ),
                          const SizedBox(height: 8),
                          const Text(
                            'Этот волонтер ещё не участвовал в проектах',
                            style: TextStyle(fontSize: 14, color: Colors.grey),
                          ),
                        ],
                      ),
                    )
                  : RefreshIndicator(
                      onRefresh: _loadVolunteerProjects,
                      child: ListView.builder(
                        padding: const EdgeInsets.all(16),
                        itemCount: _projects.length,
                        itemBuilder: (context, index) {
                          final proj = _projects[index];
                          return Card(
                            margin: const EdgeInsets.only(bottom: 16),
                            elevation: 2,
                            shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(16),
                            ),
                            child: Padding(
                              padding: const EdgeInsets.all(16),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  // Project image/placeholder
                                  Container(
                                    height: 120,
                                    width: double.infinity,
                                    decoration: BoxDecoration(
                                      borderRadius: BorderRadius.circular(12),
                                      color: Colors.grey[200],
                                    ),
                                    child: const Center(
                                      child: Icon(Icons.image, size: 40, color: Colors.grey),
                                    ),
                                  ),
                                  const SizedBox(height: 12),
                                  Text(
                                    proj['projectTitle'] ?? 'Без названия',
                                    style: const TextStyle(
                                      fontSize: 18,
                                      fontWeight: FontWeight.bold,
                                    ),
                                  ),
                                  const SizedBox(height: 8),
                                  Text(
                                    'Присоединился: ${proj['joinedAt'] != null ? '${proj['joinedAt'].day}.${proj['joinedAt'].month}.${proj['joinedAt'].year}' : 'Неизвестно'}',
                                    style: TextStyle(
                                      fontSize: 14,
                                      color: Colors.grey[600],
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          );
                        },
                      ),
                    ),
    );
  }
}