// pencarian/components/PanelDaftar0336.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDaftar0336(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.label'));
  lines.push(t ('pencarian.banner.subtitle'));
  lines.push(t("pencarian.header.help"));
  lines.push(t('pencarian.error.note'));
  lines.push(t("pencarian.banner.notice"));
  return lines;
}

