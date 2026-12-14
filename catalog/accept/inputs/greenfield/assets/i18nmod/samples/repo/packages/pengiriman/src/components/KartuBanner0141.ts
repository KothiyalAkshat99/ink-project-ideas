// pengiriman/components/KartuBanner0141.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuBanner0141(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.hint'));
  // TODO: t('pengiriman.detail.action') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.error.label"));
  lines.push(t('pengiriman.empty.subtitle'));
  return lines;
}

