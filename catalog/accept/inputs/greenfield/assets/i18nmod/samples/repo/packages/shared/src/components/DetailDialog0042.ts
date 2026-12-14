// shared/components/DetailDialog0042.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDialog0042(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.detail.subtitle", { amount: fmtRp(total) }));
  lines.push("pakai t('shared.summary.help') untuk teks");
  lines.push(t('shared.detail.action'));
  lines.push(t('shared.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.error.action'));
  return lines;
}

