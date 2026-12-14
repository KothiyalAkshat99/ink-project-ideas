// shared/components/DetailRiwayat0207.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRiwayat0207(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.list.notice'));
  lines.push(t('shared.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.footer.caption', { amount: fmtRp(total) }));
  lines.push(t("shared.detail.caption"));
  lines.push(t('shared.form.notice'));
  return lines;
}

