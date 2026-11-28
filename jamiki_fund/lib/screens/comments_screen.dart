import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/comment_provider.dart';
import '../providers/auth_provider.dart';
import '../models/comment.dart';

class CommentsScreen extends StatefulWidget {
  final String projectId;

  const CommentsScreen({super.key, required this.projectId});

  @override
  State<CommentsScreen> createState() => _CommentsScreenState();
}

class _CommentsScreenState extends State<CommentsScreen> {
  final _commentController = TextEditingController();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<CommentProvider>().loadComments(widget.projectId);
    });
  }

  @override
  void dispose() {
    _commentController.dispose();
    super.dispose();
  }

  Future<void> _addComment() async {
    if (_commentController.text.trim().isEmpty) return;

    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.user == null) return;

    await context.read<CommentProvider>().addComment(
          projectId: widget.projectId,
          userId: authProvider.user!.id,
          userName: authProvider.user!.name,
          content: _commentController.text.trim(),
          token: authProvider.token,
        );

    _commentController.clear();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Комментарии'),
        automaticallyImplyLeading: false,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: SafeArea(
        child: Consumer2<CommentProvider, AuthProvider>(
        builder: (context, commentProvider, authProvider, child) {
          final comments = commentProvider.getCommentsForProject(widget.projectId);
          final isLoading = commentProvider.isLoadingForProject(widget.projectId);
          
          return Column(
            children: [
              Expanded(
                child: isLoading && comments.isEmpty
                    ? const Center(child: CircularProgressIndicator())
                    : comments.isEmpty
                        ? const Center(child: Text('Нет комментариев'))
                        : ListView.builder(
                            padding: const EdgeInsets.all(8),
                            itemCount: comments.length,
                            itemBuilder: (context, index) {
                              final comment = comments[index];
                              return _CommentCard(comment: comment);
                            },
                          ),
              ),
              if (authProvider.isAuthenticated)
                Padding(
                  padding: const EdgeInsets.all(8),
                  child: Row(
                    children: [
                      Expanded(
                        child: TextField(
                          controller: _commentController,
                          decoration: const InputDecoration(
                            hintText: 'Добавить комментарий...',
                            border: OutlineInputBorder(),
                          ),
                        ),
                      ),
                      IconButton(
                        icon: const Icon(Icons.send),
                        onPressed: _addComment,
                      ),
                    ],
                  ),
                ),
            ],
          );
        },
        ),
      ),
    );
  }
}

class _CommentCard extends StatelessWidget {
  final Comment comment;

  const _CommentCard({required this.comment});

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      child: ListTile(
        title: Text(
          comment.userName,
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Text(comment.content),
        trailing: Text(
          _formatDate(comment.createdAt),
          style: TextStyle(fontSize: 12, color: Colors.grey[600]),
        ),
      ),
    );
  }

  String _formatDate(DateTime date) {
    final now = DateTime.now();
    final difference = now.difference(date);

    // Handle timezone: if difference is suspiciously large (e.g., exactly 3 hours),
    // it might be a timezone mismatch - adjust by checking absolute difference
    final absDifference = difference.abs();

    if (absDifference.inDays > 0) {
      return '${absDifference.inDays} дн. назад';
    } else if (absDifference.inHours > 0) {
      // If hours difference is exactly 3, it might be timezone - show minutes instead
      if (absDifference.inHours == 3 && absDifference.inMinutes < 60) {
        return '${absDifference.inMinutes} мин. назад';
      }
      return '${absDifference.inHours} ч. назад';
    } else if (absDifference.inMinutes > 0) {
      return '${absDifference.inMinutes} мин. назад';
    } else {
      return 'Только что';
    }
  }
}
