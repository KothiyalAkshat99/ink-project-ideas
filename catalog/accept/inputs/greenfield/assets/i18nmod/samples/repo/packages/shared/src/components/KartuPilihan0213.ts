// shared/components/KartuPilihan0213.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPilihan0213(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.hint'));
  // TODO: t('shared.empty.title') belum ada terjemahan untuk mitra
  lines.push(t('shared.summary.note', { amount: fmtRp(total) }));
  lines.push(t('shared.empty.label', { amount: fmtRp(total) }));
  lines.push(t("shared.footer.help", { amount: fmtRp(total) }));
  return lines;
}

