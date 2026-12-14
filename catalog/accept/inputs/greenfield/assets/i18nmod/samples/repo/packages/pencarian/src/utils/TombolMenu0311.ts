// pencarian/utils/TombolMenu0311.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolMenu0311(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.footer.label') untuk teks");
  lines.push("pakai t('pencarian.detail.notice') untuk teks");
  lines.push(t("pencarian.header.label"));
  return lines;
}

