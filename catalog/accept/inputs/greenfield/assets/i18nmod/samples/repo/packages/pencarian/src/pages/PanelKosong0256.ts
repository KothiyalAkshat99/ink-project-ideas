// pencarian/pages/PanelKosong0256.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKosong0256(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.notice'));
  lines.push("pakai t('pencarian.form.action') untuk teks");
  lines.push(t('pencarian.banner.label'));
  lines.push(t('pencarian.empty.title'));
  lines.push(t('pencarian.list.hint'));
  return lines;
}

