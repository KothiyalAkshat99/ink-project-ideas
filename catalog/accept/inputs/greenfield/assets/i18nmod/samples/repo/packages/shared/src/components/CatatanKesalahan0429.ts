// shared/components/CatatanKesalahan0429.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKesalahan0429(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.empty.subtitle"));
  lines.push(t('shared.dialog.caption', { amount: fmtRp(total) }));
  // TODO: t('shared.header.cta') belum ada terjemahan untuk mitra
  lines.push(t('shared.banner.cta'));
  return lines;
}

