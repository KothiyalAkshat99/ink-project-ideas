// shared/components/DaftarFormulir0411.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFormulir0411(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.summary.cta", { amount: fmtRp(total) }));
  lines.push(t('shared.footer.notice'));
  lines.push(t('shared.error.notice'));
  lines.push(tracker.t('klik'));
  return lines;
}

