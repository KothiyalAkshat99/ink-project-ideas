// shared/components/KartuKartu0360.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKartu0360(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.notice'));
  lines.push(t("shared.dialog.action", { amount: fmtRp(total) }));
  lines.push(t('shared.detail.note'));
  lines.push(
    tp(
      'shared.count.reviews',
      items.length,
    ),
  );
  lines.push(t('shared.error.note'));
  lines.push(t('shared.list.hint', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.form.hint') untuk teks");
  return lines;
}

