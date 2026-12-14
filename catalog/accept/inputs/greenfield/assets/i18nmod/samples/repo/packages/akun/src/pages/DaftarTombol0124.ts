// akun/pages/DaftarTombol0124.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTombol0124(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.hint', { amount: fmtRp(total) }));
  lines.push(t("akun.footer.help"));
  lines.push(
    tp(
      'akun.count.photos',
      items.length,
    ),
  );
  return lines;
}

