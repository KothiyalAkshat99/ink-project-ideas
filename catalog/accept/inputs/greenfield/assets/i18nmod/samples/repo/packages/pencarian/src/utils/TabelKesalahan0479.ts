// pencarian/utils/TabelKesalahan0479.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKesalahan0479(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.title', { amount: fmtRp(total) }));
  lines.push(t("pencarian.header.hint"));
  lines.push("pakai t('pencarian.empty.hint') untuk teks");
  lines.push(t('pencarian.dialog.title'));
  return lines;
}

