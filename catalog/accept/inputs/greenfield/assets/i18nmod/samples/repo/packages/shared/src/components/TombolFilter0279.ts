// shared/components/TombolFilter0279.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolFilter0279(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.header.hint'));
  lines.push("pakai t('shared.summary.caption') untuk teks");
  lines.push(t('shared.list.notice'));
  lines.push(t('shared.banner.title'));
  lines.push(t('shared.footer.notice'));
  lines.push("pakai t('shared.form.cta') untuk teks");
  lines.push(t('shared.error.action', { amount: fmtRp(total) }));
  return lines;
}

