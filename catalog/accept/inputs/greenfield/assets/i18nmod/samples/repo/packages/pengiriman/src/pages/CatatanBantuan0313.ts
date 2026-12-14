// pengiriman/pages/CatatanBantuan0313.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanBantuan0313(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.dialog.notice') belum ada terjemahan untuk mitra
  // TODO: t('pengiriman.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.header.subtitle"));
  return lines;
}

