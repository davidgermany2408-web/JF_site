import 'package:flutter/material.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../services/project_service.dart';
import 'volunteer_profile_screen.dart';

class ProjectVolunteersScreen extends StatefulWidget {
  final String projectId;
  final String projectTitle;

  const ProjectVolunteersScreen({
    super.key,
    required this.projectId,
    required this.projectTitle,
  });

  @override
  State<ProjectVolunteersScreen> createState() => _ProjectVolunteersScreenState();
}

class _ProjectVolunteersScreenState extends State<ProjectVolunteersScreen> {
  final ProjectService _projectService = ProjectService();
  bool _isLoading = true;
  List<Map<String, dynamic>> _volunteers = [];

  @override
  void initState() {
    super.initState();
    _loadVolunteers();
  }

  Future<void> _loadVolunteers() async {
    try {
      final volunteers = await _projectService.getProjectVolunteers(widget.projectId);
      if (mounted) {
        setState(() {
          _volunteers = volunteers;
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _isLoading = false;
        });
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Ошибка загрузки: $e'), backgroundColor: Colors.red),
        );
      }
    }
  }

  String _formatDate(DateTime date) {
    return '${date.day}.${date.month}.${date.year} ${date.hour.toString().padLeft(2, '0')}:${date.minute.toString().padLeft(2, '0')}';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Волонтеры: ${widget.projectTitle}'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _volunteers.isEmpty
              ? Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      const Icon(Icons.volunteer_activism, size: 64, color: Colors.grey),
                      const SizedBox(height: 16),
                      const Text(
                        'Пока нет волонтеров',
                        style: TextStyle(fontSize: 18, color: Colors.grey),
                      ),
                      const SizedBox(height: 8),
                      const Text(
                        'Волонтеры появятся здесь после заполнения анкеты',
                        style: TextStyle(fontSize: 14, color: Colors.grey),
                        textAlign: TextAlign.center,
                      ),
                    ],
                  ),
                )
              : RefreshIndicator(
                  onRefresh: _loadVolunteers,
                  child: ListView.builder(
                    padding: const EdgeInsets.all(16),
                    itemCount: _volunteers.length,
                    itemBuilder: (context, index) {
                      final volunteer = _volunteers[index];
                      final userName = volunteer['user_name'] ?? 'Неизвестно';
                      final userAvatar = volunteer['user_avatar'];
                      final phone = volunteer['volunteer_phone'];
                      final email = volunteer['volunteer_email'];
                      final skills = volunteer['volunteer_skills'];
                      final motivation = volunteer['volunteer_motivation'];
                      final availability = volunteer['volunteer_availability'];
                      final joinedAt = volunteer['joined_at'];
                      final volunteerId = volunteer['user_id'];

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
                              // Header with avatar and name
                              InkWell(
                                onTap: () {
                                  if (volunteerId != null) {
                                    Navigator.push(
                                      context,
                                      MaterialPageRoute(
                                        builder: (_) => VolunteerProfileScreen(
                                          volunteerId: volunteerId,
                                          volunteerName: userName,
                                        ),
                                      ),
                                    ).then((_) {
                                      _loadVolunteers();
                                    });
                                  }
                                },
                                child: Row(
                                  children: [
                                    CircleAvatar(
                                      radius: 28,
                                      backgroundColor: Colors.green[100],
                                      backgroundImage: userAvatar != null && userAvatar.isNotEmpty
                                          ? CachedNetworkImageProvider(userAvatar)
                                          : null,
                                      child: userAvatar == null || userAvatar.isEmpty
                                          ? Text(
                                              userName.isNotEmpty ? userName[0].toUpperCase() : '?',
                                              style: const TextStyle(
                                                fontSize: 24,
                                                fontWeight: FontWeight.bold,
                                                color: Colors.green,
                                              ),
                                            )
                                          : null,
                                    ),
                                    const SizedBox(width: 16),
                                    Expanded(
                                      child: Column(
                                        crossAxisAlignment: CrossAxisAlignment.start,
                                        children: [
                                          Text(
                                            userName,
                                            style: const TextStyle(
                                              fontSize: 18,
                                              fontWeight: FontWeight.bold,
                                          ),
                                        ),
                                        if (joinedAt != null)
                                          Text(
                                            'Присоединился: ${_formatDate(DateTime.parse(joinedAt))}',
                                            style: TextStyle(
                                              fontSize: 12,
                                              color: Colors.grey[600],
                                            ),
                                          ),
                                      ],
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                              const SizedBox(height: 16),
                              const Divider(),
                              const SizedBox(height: 12),

                              // Contact Info
                              if (phone != null && phone.isNotEmpty) ...[
                                _buildInfoRow(Icons.phone, 'Телефон', phone),
                                const SizedBox(height: 8),
                              ],
                              if (email != null && email.isNotEmpty) ...[
                                _buildInfoRow(Icons.email, 'Email', email),
                                const SizedBox(height: 8),
                              ],

                              // Skills
                              if (skills != null && skills.isNotEmpty) ...[
                                _buildInfoRow(Icons.psychology, 'Навыки и опыт', skills, multiline: true),
                                const SizedBox(height: 8),
                              ],

                              // Motivation
                              if (motivation != null && motivation.isNotEmpty) ...[
                                _buildInfoRow(Icons.favorite, 'Мотивация', motivation, multiline: true),
                                const SizedBox(height: 8),
                              ],

                              // Availability
                              if (availability != null && availability.isNotEmpty) ...[
                                _buildInfoRow(Icons.access_time, 'Доступность', availability, multiline: true),
                                const SizedBox(height: 8),
                              ],

                              // If no form data
                              if ((phone == null || phone.isEmpty) &&
                                  (email == null || email.isEmpty) &&
                                  (skills == null || skills.isEmpty) &&
                                  (motivation == null || motivation.isEmpty) &&
                                  (availability == null || availability.isEmpty)) ...[
                                Text(
                                  'Анкета не заполнена',
                                  style: TextStyle(
                                    fontSize: 14,
                                    color: Colors.grey[600],
                                    fontStyle: FontStyle.italic,
                                  ),
                                ),
                              ],
                            ],
                          ),
                        ),
                      );
                    },
                  ),
                ),
    );
  }

  Widget _buildInfoRow(IconData icon, String label, String value, {bool multiline = false}) {
    return Row(
      crossAxisAlignment: multiline ? CrossAxisAlignment.start : CrossAxisAlignment.center,
      children: [
        Icon(icon, size: 20, color: Colors.grey[600]),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                label,
                style: TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w500,
                  color: Colors.grey[600],
                ),
              ),
              const SizedBox(height: 2),
              Text(
                value,
                style: const TextStyle(fontSize: 14),
                maxLines: multiline ? null : 1,
                overflow: multiline ? TextOverflow.visible : TextOverflow.ellipsis,
              ),
            ],
          ),
        ),
      ],
    );
  }
}