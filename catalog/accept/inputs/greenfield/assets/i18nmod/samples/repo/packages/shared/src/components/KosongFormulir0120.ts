// shared/components/KosongFormulir0120.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFormulir0120(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.action', { amount: fmtRp(total) }));
  lines.push(t('shared.footer.action', { amount: fmtRp(total) }));
  lines.push(t('shared.list.cta'));
  lines.push(t('shared.list.label'));
  lines.push("pakai t('shared.error.title') untuk teks");
  return lines;
}

